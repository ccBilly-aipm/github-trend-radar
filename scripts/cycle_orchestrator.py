#!/usr/bin/env python3
"""
GitHub Trend Radar v2.0 — 单入口总控编排器（并发互斥锁 + 熔断 + 定时巡检 + 动态提示词编译）
零第三方依赖（兼容 macOS Python 3.9+），支持 4 种标准模式：
  1. --mode daily-engine   : 每日定时 0-Token 全自动引擎（瘦身缓存 → 全库巡检 → 周期冷门发现 → 想法匹配/扩搜/派单 → 信号同步/门禁 → 熔断落盘 → 留存体检 → 编译动态提示词 → 看板刷新 → 运行日志）
  2. --mode post-worker    : 便宜模型（Worker）每次跑完后的统一收尾（过硬门禁 + 更新熔断/日预算 + 刷新匹配与派单 + 重编下轮提示词）
  3. --mode post-brain     : 高阶大脑（Codex）维护/批准淘汰后的统一收尾（执行批准删除 + 缓存瘦身 + 过门禁 + 刷新看板/公开导出 + 重编下轮提示词）
  4. --mode audit-snapshot : 为规则架构师生成最新全景体检报告包 prompts/runtime/architect_audit_packet.md
"""

from __future__ import annotations

import argparse
import fcntl
import json
import os
import shlex
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import TextIO

from github_api import atomic_save_json

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
DB_DIR = ROOT / "db"
MEMORY_DIR = ROOT / "memory"
LOCK_PATH = MEMORY_DIR / ".radar.lock"
FRONTIER_PATH = MEMORY_DIR / "research_frontier.json"


def load_json(path: Path, default=None):
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return default


def legacy_lock_busy(info: dict, modified_at: float, stale_minutes: int) -> bool:
    if info.get("protocol") == "flock":
        return False
    pid = info.get("pid")
    if isinstance(pid, int) and 0 < pid <= 2**31 - 1:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        return True
    # A legacy process may still be writing its newly created lock.
    return datetime.now(timezone.utc).timestamp() - modified_at < stale_minutes * 60


def acquire_lock(mode: str, stale_minutes: int = 45) -> TextIO | None:
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    while True:
        try:
            lock = LOCK_PATH.open("x+", encoding="utf-8")
            created = True
        except FileExistsError:
            try:
                lock = LOCK_PATH.open("r+", encoding="utf-8")
            except FileNotFoundError:
                continue  # An old owner released its lock before open().
            created = False

        try:
            # On first creation a contender can briefly inspect the empty file.
            # The creator waits for that check; every existing-file caller is nonblocking.
            flags = fcntl.LOCK_EX if created else fcntl.LOCK_EX | fcntl.LOCK_NB
            fcntl.flock(lock, flags)
        except BlockingIOError:
            lock.close()
            print("[BUSY] 另一进程持有调度锁。")
            return None
        try:
            stat = os.fstat(lock.fileno())
            try:
                current_stat = LOCK_PATH.stat()
            except FileNotFoundError:
                current_stat = None
            if current_stat is None or not os.path.samestat(stat, current_stat):
                lock.close()
                continue
            if not created:
                try:
                    info = json.load(lock)
                except ValueError:
                    info = {}
                if legacy_lock_busy(info if isinstance(info, dict) else {}, stat.st_mtime, stale_minutes):
                    lock.close()
                    print("[BUSY] 旧版调度锁仍在使用中。")
                    return None
            payload = {
                "protocol": "flock",
                "pid": os.getpid(),
                "mode": mode,
                "started_at": datetime.now(timezone.utc).isoformat(),
            }
            lock.seek(0)
            json.dump(payload, lock)
            lock.truncate()
            lock.flush()
            return lock
        except BaseException:
            lock.close()
            raise


def run_step(title: str, script_name: str, extra_args: list[str], allow_fail: bool = False) -> int:
    cmd = [sys.executable, str(SCRIPTS_DIR / script_name)] + extra_args
    print(f"\n>>> [{title}] {' '.join([script_name] + extra_args)}")
    proc = subprocess.run(cmd, cwd=str(ROOT))
    if proc.returncode != 0 and not allow_fail:
        print(f"[ERROR] 步骤失败（exit={proc.returncode}）：{title}")
    return proc.returncode


def update_circuit_breaker(strict_passed: bool, failure_reason: str = "") -> None:
    policy = load_json(DB_DIR / "lifecycle_policy.json", default={})
    max_fail = int((policy.get("circuit_breakers") or {}).get("max_consecutive_strict_failures", 2))
    frontier = load_json(FRONTIER_PATH)
    if not frontier:
        return
    cb = frontier.setdefault("circuit_breaker", {"open": False, "consecutive_strict_failures": 0, "reason": ""})
    if strict_passed:
        cb["consecutive_strict_failures"] = 0
        cb["open"] = False
        cb["reason"] = ""
        frontier["cycle_number"] = int(frontier.get("cycle_number") or 1) + 1
    else:
        cb["consecutive_strict_failures"] = int(cb.get("consecutive_strict_failures") or 0) + 1
        if cb["consecutive_strict_failures"] >= max_fail:
            cb["open"] = True
            cb["reason"] = failure_reason or f"连续 {cb['consecutive_strict_failures']} 次硬门禁校验失败"
            print(f"[CIRCUIT BREAKER OPEN] {cb['reason']}，已自动暂停后续定时 Worker 派单！")
    atomic_save_json(FRONTIER_PATH, frontier)


def should_run_discover_gems(interval_days: int = 3) -> bool:
    disc_path = MEMORY_DIR / "discovered_candidates.json"
    if not disc_path.exists():
        return True
    data = load_json(disc_path, default={})
    gen = data.get("generated_at")
    if not gen:
        return True
    try:
        dt = datetime.fromisoformat(str(gen).replace("Z", "+00:00"))
        return (datetime.now(timezone.utc) - dt) >= timedelta(days=interval_days)
    except ValueError:
        return True


def append_run_log(entry: dict) -> None:
    """向 memory/run_log.jsonl 追加一行标准 JSON 运行记录。"""
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    with (MEMORY_DIR / "run_log.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def mode_daily_engine(skip_network: bool, exec_worker_cmd: str | None) -> int:
    policy = load_json(DB_DIR / "lifecycle_policy.json", default={})
    pe_cfg = policy.get("prompt_evolution") or {}
    gem_interval = int(pe_cfg.get("discover_gems_interval_days", 3))

    run_step("运行态垃圾回收（缓存瘦身与日志滚动）", "lifecycle_manager.py", ["--gc-runtime"])

    patrol_status = "skipped_no_network"
    if not skip_network:
        rc = run_step("全库增量巡检（种子 + 活跃非种子仓）", "patrol_gatekeeper.py", ["--patrol"], allow_fail=True)
        if rc == 2:
            print("[WARN] GitHub API 触发限流，跳过后续联网扩搜，继续本地匹配与提示词编译。")
            patrol_status = "degraded_rate_limited"
            skip_network = True
        elif rc != 0:
            patrol_status = "partial_degraded"
        else:
            patrol_status = "ok"

    if not skip_network and should_run_discover_gems(gem_interval):
        run_step("周期性大牛动态冷门发现", "harvest_builders.py", ["--discover-gems"], allow_fail=True)

    idea_args = ["--validate-ideas", "--match", "--build-missions"]
    if not skip_network:
        idea_args = ["--validate-ideas", "--match", "--search-gaps", "--build-missions"]
    run_step("想法匹配、缺口/分支搜仓与统一派单", "idea_radar.py", idea_args, allow_fail=True)

    strict_rc = run_step(
        "人物信号同步与严格硬门禁", "patrol_gatekeeper.py", ["--sync-signals", "--validate", "--strict"], allow_fail=True
    )
    # 先落盘熔断状态与 cycle_number，再扫描/编译/刷新看板，确保提示词与看板 100% 同步本轮状态。
    update_circuit_breaker(strict_rc == 0, "daily-engine 严格硬门禁校验未通过")
    run_step("生命周期留存评估与健康体检", "lifecycle_scan.py", ["--scan"])
    run_step("编译最新固定路径动态提示词", "prompt_compiler.py", ["--compile"])
    dashboard_rc = run_step("用最终状态刷新看板", "patrol_gatekeeper.py", ["--build-dashboard"], allow_fail=True)

    now = datetime.now(timezone.utc)
    append_run_log({
        "timestamp": now.isoformat(),
        "run_id": f"daily-engine-{now.strftime('%Y%m%d-%H%M%S')}",
        "mode": "daily_engine",
        "strict_validation": "passed" if strict_rc == 0 else "failed",
        "patrol_status": patrol_status,
        "repos_checked": 0,
        "repos_deep_read": 0,
        "summary": (
            f"daily-engine 完成：严格门禁{'通过' if strict_rc == 0 else '失败'}，巡检 {patrol_status}，"
            f"生命周期扫描/提示词/看板已按最终状态刷新（dashboard_rc={dashboard_rc}）。"
        ),
    })

    if strict_rc != 0 or dashboard_rc != 0:
        return 1

    # 可选：若用户显式配置了本机便宜模型 CLI 唤起命令，在安全条件下自动启动 Worker
    if exec_worker_cmd:
        frontier = load_json(FRONTIER_PATH, default={})
        missions = load_json(MEMORY_DIR / "worker_missions.json", default={"missions": []})
        cb = frontier.get("circuit_breaker") or {}
        daily_cap = int(pe_cfg.get("worker_daily_repo_cap", 15))
        done_today = int((frontier.get("daily_worker_reads") or {}).get("count") or 0)
        if cb.get("open"):
            print("[SKIP] 熔断器处于打开状态，跳过自动唤起 Worker。")
        elif not (missions.get("missions") or []):
            print("[SKIP] 派单队列为空，0-Token 跳过自动唤起 Worker。")
        elif done_today >= daily_cap:
            print(f"[SKIP] 今日已达 Worker 上限（{done_today}/{daily_cap}），跳过自动唤起。")
        else:
            print(f"\n>>> [自动唤起外部 Worker CLI] {exec_worker_cmd}")
            subprocess.run(shlex.split(exec_worker_cmd), cwd=str(ROOT), check=False)

    return 0


def worker_frontier() -> dict:
    if not FRONTIER_PATH.exists():
        from prompt_compiler import init_or_sync_frontier
        return init_or_sync_frontier()
    # Accounting must not silently reset on malformed or inaccessible state.
    with FRONTIER_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def mode_post_worker(repos_done: int) -> int:
    frontier = worker_frontier()
    pending = frontier.get("_pending_post_worker")
    if pending is not None and pending != repos_done:
        print(f"[ERROR] 上轮收尾尚未完成，请用 --repos-done {pending} 重试。")
        return 1

    rc = run_step("同步人物信号与严格硬门禁", "patrol_gatekeeper.py", ["--sync-signals", "--validate", "--strict"])
    if rc:
        update_circuit_breaker(False, "post-worker 严格硬门禁校验未通过")
        run_step("更新门禁状态提示词", "prompt_compiler.py", ["--compile"])
        return rc

    rc = run_step("刷新本地想法匹配与派单队列", "idea_radar.py", ["--validate-ideas", "--match", "--build-missions"])
    if rc:
        return rc
    rc = run_step("生命周期只读体检", "lifecycle_scan.py", ["--scan"])
    if rc:
        return rc

    frontier = worker_frontier()
    cb = frontier.setdefault("circuit_breaker", {})
    if not cb.get("open"):
        cb.update(open=False, consecutive_strict_failures=0, reason="")
    # The checkpoint and the budget are one atomic write. Render retries
    # after a failure or process restart reuse the already accounted cycle.
    if pending is None:
        today = datetime.now(timezone.utc).date().isoformat()
        reads = frontier.get("daily_worker_reads") or {}
        previously_read = int(reads.get("count") or 0) if reads.get("date") == today else 0
        frontier["daily_worker_reads"] = {"date": today, "count": previously_read + repos_done}
        frontier["cycle_number"] = int(frontier.get("cycle_number") or 1) + 1
        frontier["_pending_post_worker"] = repos_done
    atomic_save_json(FRONTIER_PATH, frontier)

    rc = run_step("编译下轮动态提示词", "prompt_compiler.py", ["--compile"])
    if rc:
        return rc
    rc = run_step("用最终队列和运行状态刷新看板", "patrol_gatekeeper.py", ["--build-dashboard"])
    if rc:
        return rc

    frontier = worker_frontier()
    frontier.pop("_pending_post_worker")
    atomic_save_json(FRONTIER_PATH, frontier)

    lifecycle = load_json(MEMORY_DIR / "lifecycle_report.json", default={})
    if lifecycle.get("brain_maintenance_recommended"):
        print("\n[NOTICE] 已命中 Brain 自动维护触发条件：" + ", ".join(lifecycle.get("brain_trigger_flags") or []))
        print("[NEXT] 建议将 prompts/runtime/brain_next_run.md 交给 Codex 执行本轮审校、提纯与淘汰！")
    return 0


def mode_post_brain(clean_legacy_prompts: bool) -> int:
    lm_args = ["--gc-runtime", "--apply-approved"]
    if clean_legacy_prompts:
        lm_args.append("--clean-legacy-prompts")
    gc_rc = run_step("执行 Brain 批准的提纯后物理删除与运行态瘦身", "lifecycle_manager.py", lm_args, allow_fail=True)

    run_step("刷新想法校验、本地匹配与派单队列", "idea_radar.py", ["--validate-ideas", "--match", "--build-missions"])
    strict_rc = run_step(
        "信号同步与严格硬门禁", "patrol_gatekeeper.py", ["--sync-signals", "--validate", "--strict"], allow_fail=True
    )

    # 记录最新 Brain 维护时间并重置熔断（若门禁通过）
    frontier = load_json(FRONTIER_PATH)
    if frontier:
        frontier["last_brain_maintenance_at"] = datetime.now(timezone.utc).isoformat()
        atomic_save_json(FRONTIER_PATH, frontier)
    update_circuit_breaker(strict_rc == 0, "post-brain 严格硬门禁校验未通过")

    # 状态落盘后重跑扫描并编译，最后才刷新看板/公开导出，彻底消除旧 purge 告警残留
    run_step("重跑生命周期扫描（同步最新状态）", "lifecycle_scan.py", ["--scan"])
    run_step("重新编译下轮 Worker / Brain / Architect 动态提示词", "prompt_compiler.py", ["--compile"])
    run_step("用最终状态刷新看板", "patrol_gatekeeper.py", ["--build-dashboard"], allow_fail=True)
    run_step("刷新公开版 llms.txt 与 public_trends.json", "export_public_repo.py", [], allow_fail=True)
    return 1 if (gc_rc != 0 or strict_rc != 0) else 0


def mode_audit_snapshot() -> int:
    run_step("全库生命周期体检扫描", "lifecycle_scan.py", ["--scan"])
    run_step("生成架构师体检报告包", "prompt_compiler.py", ["--compile"])
    print(f"\n[OK] 架构师回访体检包已就绪：{ROOT / 'prompts' / 'runtime' / 'architect_audit_packet.md'}")
    return 0


def main():
    parser = argparse.ArgumentParser(description="GitHub Trend Radar v2.0 — 统一调度总控编排器")
    parser.add_argument(
        "--mode",
        required=True,
        choices=["daily-engine", "post-worker", "post-brain", "audit-snapshot"],
        help="执行模式",
    )
    parser.add_argument("--skip-network", action="store_true", help="daily-engine 模式下跳过 GitHub 联网请求（仅本地刷新）")
    parser.add_argument("--repos-done", type=int, default=0, help="post-worker 模式下传入本轮完成的仓库数以计入日预算")
    parser.add_argument("--clean-legacy-prompts", action="store_true", help="post-brain 模式下顺带清理已退役旧 Prompt")
    parser.add_argument("--exec-worker-cmd", type=str, default=None, help="daily-engine 完成后可选自动唤起的本地 Worker CLI 命令（默认不执行）")
    args = parser.parse_args()

    policy = load_json(DB_DIR / "lifecycle_policy.json", default={})
    stale_min = int((policy.get("circuit_breakers") or {}).get("lock_stale_minutes", 45))

    if args.repos_done < 0:
        parser.error("--repos-done 必须是非负整数")
    lock = acquire_lock(args.mode, stale_minutes=stale_min)
    if lock is None:
        sys.exit(3)

    try:
        if args.mode == "daily-engine":
            rc = mode_daily_engine(skip_network=args.skip_network, exec_worker_cmd=args.exec_worker_cmd)
        elif args.mode == "post-worker":
            rc = mode_post_worker(repos_done=args.repos_done)
        elif args.mode == "post-brain":
            rc = mode_post_brain(clean_legacy_prompts=args.clean_legacy_prompts)
        else:
            rc = mode_audit_snapshot()
        sys.exit(rc)
    finally:
        lock.close()


if __name__ == "__main__":
    main()
