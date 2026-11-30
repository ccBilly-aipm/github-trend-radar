#!/usr/bin/env python3
"""GitHub Trend Radar — 多 CLI Worker 安全唤起适配器。

既可作为
    python3 scripts/cycle_orchestrator.py --mode daily-engine \
        --exec-worker-cmd "python3 scripts/worker_runner.py --adapter traecli --from-orchestrator"
的子进程，也可独立手动触发。主流程：

1. 前置 0-Token 安全闸门（提示词存在/无跳过标记、熔断器、日预算、派单队列、调度锁）；
2. 按适配器或自定义模板组装目标 CLI 命令（traecli / codex / claude / generic）；
3. 带超时保护地执行，并把元信息 + stdout + stderr 落盘到 ops/launchd/logs/；
4. 对比执行前后的 db/repos_index.json 计算实际深读仓增量；
5. --auto-post-worker 且非 --from-orchestrator 时自动调用 post-worker 收尾闭环。

零第三方依赖，兼容 Python 3.9+。
"""

from __future__ import annotations

import argparse
import fcntl
import json
import os
import shlex
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_TIMEOUT_SECONDS = 1200
DEFAULT_DAILY_REPO_CAP = 15
DEFAULT_BATCH_SIZE = 5
DEFAULT_LOCK_STALE_MINUTES = 45
PROMPT_REL_PATH = "prompts/runtime/worker_next_run.md"
REPOS_INDEX_REL_PATH = "db/repos_index.json"
RUN_LOG_REL_PATH = "memory/run_log.jsonl"
SKIP_MARKERS = ("[CIRCUIT BREAKER OPEN]", "[DAILY CAP REACHED]", "[QUEUE EMPTY]")
BANNER_SCAN_LINES = 30
TRIGGER_TEMPLATE = "请进入 {workdir}，完整阅读并执行 " + PROMPT_REL_PATH + "。"
ADAPTERS = ("traecli", "codex", "claude", "generic")
ADAPTER_PRESETS = {
    "traecli": {"arg": ["{bin}", "exec", "{trigger_text}"], "stdin": ["{bin}", "exec", "-"]},
    "codex": {"arg": ["{bin}", "exec", "{trigger_text}"], "stdin": ["{bin}", "exec"]},
    "claude": {"arg": ["{bin}", "-p", "{trigger_text}"], "stdin": ["{bin}", "-p"]},
}


class UsageError(Exception):
    """命令行用法错误（返回非零退出码，区别于预检的 0-Token 静默跳过）。"""


def today_utc() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def load_json(path: Path, default=None):
    try:
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def read_policy(root: Path) -> dict:
    policy = load_json(root / "db" / "lifecycle_policy.json", default={})
    return policy if isinstance(policy, dict) else {}


def budget_state(root: Path, policy: dict) -> dict:
    """汇总今日预算、派单队列与执行前前沿状态，供预检与 dry-run 复用。"""
    pe_cfg = policy.get("prompt_evolution") or {}
    cap = int(pe_cfg.get("worker_daily_repo_cap", DEFAULT_DAILY_REPO_CAP))
    batch = int(pe_cfg.get("worker_batch_size", DEFAULT_BATCH_SIZE))
    frontier = load_json(root / "memory" / "research_frontier.json", default={})
    if not isinstance(frontier, dict):
        frontier = {}
    reads = frontier.get("daily_worker_reads")
    used = int(reads.get("count") or 0) if isinstance(reads, dict) and reads.get("date") == today_utc() else 0
    remaining = max(0, cap - used)
    missions_doc = load_json(root / "memory" / "worker_missions.json", default={})
    missions = missions_doc.get("missions") if isinstance(missions_doc, dict) else None
    if not isinstance(missions, list):
        missions = []
    planned = min(batch, remaining, len(missions))
    return {
        "cap": cap,
        "used": used,
        "remaining": remaining,
        "batch": batch,
        "missions": missions,
        "planned": planned,
        "frontier": frontier,
    }


def lock_is_busy(root: Path, policy: dict) -> str | None:
    """探测 memory/.radar.lock 是否被活进程占用；只读探测，不修改锁文件。"""
    lock_path = root / "memory" / ".radar.lock"
    if not lock_path.exists():
        return None
    stale_minutes = int((policy.get("circuit_breakers") or {}).get("lock_stale_minutes", DEFAULT_LOCK_STALE_MINUTES))
    try:
        fh = lock_path.open("r", encoding="utf-8", errors="replace")
    except OSError:
        return f"调度锁文件不可读：{lock_path}（保守跳过）"
    try:
        try:
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return "另一个进程正持有调度锁 memory/.radar.lock（flock）"
        except OSError as exc:
            return f"调度锁探测失败：{exc}"
        fh.seek(0)
        try:
            info = json.load(fh)
        except ValueError:
            info = {}
        if isinstance(info, dict) and info.get("protocol") != "flock":
            pid = info.get("pid")
            if isinstance(pid, int) and 0 < pid <= 2**31 - 1:
                try:
                    os.kill(pid, 0)
                except ProcessLookupError:
                    return None
                except PermissionError:
                    return f"旧版调度锁被存活进程 {pid} 持有"
                return f"旧版调度锁被存活进程 {pid} 持有"
            try:
                age = time.time() - lock_path.stat().st_mtime
            except OSError:
                age = 0.0
            if age < stale_minutes * 60:
                return f"旧版调度锁文件较新（{int(age)}s < {stale_minutes * 60}s）"
        return None
    finally:
        fh.close()


def preflight(root: Path, *, from_orchestrator: bool, skip_lock_check: bool):
    """返回 (是否通过, 原因, policy, state, prompt_text)。任一不通过均由调用方以 0 退出。"""
    prompt_path = root / PROMPT_REL_PATH
    if not prompt_path.is_file():
        return False, f"提示词文件不存在：{prompt_path}", None, None, None
    try:
        prompt_text = prompt_path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return False, f"提示词文件不可读：{exc}", None, None, None
    # 编译器永远把状态横幅写在文件顶部（第 6 行附近），而正文模板的操作说明
    # （prompts/templates/worker_loop_template.md）在反引号里也写着这三个标记。
    # 若全文匹配会把正常派单误判为跳过、导致 Runner 永久自锁，故只扫描顶部横幅区。
    banner_text = "\n".join(prompt_text.splitlines()[:BANNER_SCAN_LINES])
    for marker in SKIP_MARKERS:
        if marker in banner_text:
            return False, f"顶部横幅包含跳过标记 {marker}（引擎已判定本轮无需执行）", None, None, prompt_text

    policy = read_policy(root)
    state = budget_state(root, policy)
    frontier = state["frontier"]

    cb = frontier.get("circuit_breaker")
    if isinstance(cb, dict) and cb.get("open"):
        return False, "熔断器已打开（circuit_breaker.open=true），等待 Brain 介入", policy, state, prompt_text

    reads = frontier.get("daily_worker_reads")
    if isinstance(reads, dict) and reads.get("date") == today_utc():
        used = int(reads.get("count") or 0)
        if used >= state["cap"]:
            return False, f"今日 Worker 深读已达上限（{used}/{state['cap']} 仓）", policy, state, prompt_text

    if not state["missions"]:
        return False, "派单队列为空（memory/worker_missions.json 中 missions 为空）", policy, state, prompt_text

    if not (from_orchestrator or skip_lock_check):
        busy_reason = lock_is_busy(root, policy)
        if busy_reason:
            return False, busy_reason, policy, state, prompt_text

    return True, "", policy, state, prompt_text


def substitute_token(token: str, mapping: dict) -> str:
    for key, value in mapping.items():
        token = token.replace(key, value)
    return token


def build_command(args, root: Path, prompt_path: Path) -> list[str]:
    trigger_text = TRIGGER_TEMPLATE.format(workdir=str(root))
    mapping = {
        "{prompt_file}": str(prompt_path),
        "{prompt_rel}": PROMPT_REL_PATH,
        "{workdir}": str(root),
        "{trigger_text}": trigger_text,
        "{bin}": args.bin or args.adapter,
    }

    if args.cmd_template:
        try:
            tokens = shlex.split(args.cmd_template)
        except ValueError as exc:
            raise UsageError(f"--cmd-template 无法解析：{exc}")
        if not tokens:
            raise UsageError("--cmd-template 为空，无法组装命令")
        argv = [substitute_token(token, mapping) for token in tokens]
        if args.bin:
            argv[0] = args.bin
        return argv

    preset = ADAPTER_PRESETS.get(args.adapter)
    if preset is None:
        raise UsageError(
            "--adapter generic 必须同时提供 --cmd-template。示例：\n"
            "  python3 scripts/worker_runner.py --adapter generic "
            "--cmd-template \"my-cheap-cli '{trigger_text}'\""
        )
    return [substitute_token(token, mapping) for token in preset[args.input_mode]]


def repo_snapshot(root: Path) -> dict:
    """记录 db/repos_index.json 的 items 键及各仓 last_read_at 快照。"""
    doc = load_json(root / REPOS_INDEX_REL_PATH, default={})
    items = doc.get("items") if isinstance(doc, dict) else None
    snapshot = {}
    if isinstance(items, dict):
        for full_name, item in items.items():
            last_read = ""
            if isinstance(item, dict):
                snap = item.get("snapshot")
                if isinstance(snap, dict):
                    last_read = str(snap.get("last_read_at") or "")
                if not last_read:
                    last_read = str(item.get("last_read_at") or "")
            snapshot[str(full_name)] = last_read
    return snapshot


def detected_repos_done(before: dict, after: dict) -> int:
    added = set(after) - set(before)
    updated = {name for name in set(after) & set(before) if after[name] != before[name]}
    return len(added) + len(updated)


def count_lines(path: Path) -> int:
    try:
        with path.open("rb") as fh:
            return sum(1 for _ in fh)
    except OSError:
        return 0


def execute_child(root: Path, argv: list[str], *, input_mode: str, prompt_text: str, timeout: int):
    """执行外部 CLI；超时先 terminate 再 kill，返回 (rc, stdout, stderr, elapsed, timed_out)。"""
    stdin_data = prompt_text if input_mode == "stdin" else None
    started = time.time()
    process = subprocess.Popen(
        argv,
        cwd=str(root),
        stdin=subprocess.PIPE if input_mode == "stdin" else subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    timed_out = False
    try:
        stdout, stderr = process.communicate(input=stdin_data, timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        process.terminate()
        try:
            stdout, stderr = process.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            stdout, stderr = process.communicate()
        rc = 124
    else:
        rc = process.returncode
    return rc, stdout or "", stderr or "", time.time() - started, timed_out


def unique_log_path(log_dir: Path, stamp: str) -> Path:
    path = log_dir / f"worker_{stamp}.log"
    counter = 2
    while path.exists():
        path = log_dir / f"worker_{stamp}-{counter}.log"
        counter += 1
    return path


def write_run_log(log_dir: Path, meta: dict, stdout: str, stderr: str, rc: int, elapsed: float, detected: int, timed_out: bool) -> Path:
    log_dir.mkdir(parents=True, exist_ok=True)
    path = unique_log_path(log_dir, datetime.now().strftime("%Y%m%d-%H%M%S"))
    lines = [
        "=== GitHub Trend Radar Worker Runner ===",
        f"started_at: {meta['started_at']}",
        f"root: {meta['root']}",
        f"adapter: {meta['adapter']}",
        f"input_mode: {meta['input_mode']}",
        f"timeout_seconds: {meta['timeout']}",
        f"prompt_file: {meta['prompt_file']}",
        f"argv: {json.dumps(meta['argv'], ensure_ascii=False)}",
        "",
        "--- stdout ---",
        stdout.rstrip("\n"),
        "",
        "--- stderr ---",
        stderr.rstrip("\n"),
        "",
        "--- result ---",
        f"exit_code: {rc}",
        f"timed_out: {timed_out}",
        f"elapsed_seconds: {elapsed:.1f}",
        f"detected_repos_done: {detected}",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="GitHub Trend Radar 多 CLI Worker 安全唤起适配器（0-Token 预检 + 超时保护 + 日志 + 增量探测）",
    )
    parser.add_argument("--adapter", choices=list(ADAPTERS), default="generic", help="目标 CLI 适配器（默认 generic，需配合 --cmd-template）")
    parser.add_argument("--cmd-template", default=None, help="自定义命令模板，占位符：{prompt_file} {prompt_rel} {workdir} {trigger_text} {bin}")
    parser.add_argument("--bin", default=None, help="覆盖预设中的可执行文件名（如 traecli / codex / claude 的绝对路径）")
    parser.add_argument("--input-mode", choices=["arg", "stdin"], default="arg", help="arg=短触发语作参数（默认）；stdin=完整 Prompt 通过标准输入传入")
    parser.add_argument("--dry-run", action="store_true", help="只做预检并打印完整命令，不启动子进程")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SECONDS, help=f"子进程超时秒数（默认 {DEFAULT_TIMEOUT_SECONDS}）")
    parser.add_argument("--root", default=None, help="项目根目录（默认为本脚本上级目录，便于测试沙箱）")
    parser.add_argument("--skip-lock-check", action="store_true", help="跳过 memory/.radar.lock 冲突检查")
    parser.add_argument("--from-orchestrator", action="store_true", help="由 cycle_orchestrator.py 子进程调用：跳过锁检查且不递归 post-worker")
    parser.add_argument("--auto-post-worker", action="store_true", help="外部 CLI 成功后自动调用 cycle_orchestrator.py --mode post-worker 收尾")
    args = parser.parse_args(argv)
    if args.timeout <= 0:
        parser.error("--timeout 必须是正整数")
    return args


def main(argv=None) -> int:
    args = parse_args(argv)
    root = Path(args.root).expanduser().resolve() if args.root else Path(__file__).resolve().parent.parent

    ok, reason, _policy, state, prompt_text = preflight(
        root,
        from_orchestrator=args.from_orchestrator,
        skip_lock_check=args.skip_lock_check,
    )
    if not ok:
        print(f"[SKIP] 0-Token 预检拦截：{reason}")
        print(f"[SKIP] 未唤起任何外部 CLI（root={root}）")
        return 0

    prompt_path = root / PROMPT_REL_PATH
    try:
        command = build_command(args, root, prompt_path)
    except UsageError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    if args.dry_run:
        print("=== Worker Runner Dry Run（未启动子进程）===")
        print(f"adapter: {args.adapter}")
        print(f"input_mode: {args.input_mode}")
        print(f"workdir: {root}")
        print(f"prompt_file: {prompt_path}")
        print("argv: " + json.dumps(command, ensure_ascii=False))
        print(f"timeout_seconds: {args.timeout}")
        print(f"daily_budget: {state['used']}/{state['cap']}（剩余 {state['remaining']}）")
        print(f"planned_repos: {state['planned']}（队列 {len(state['missions'])} 项，单批上限 {state['batch']}）")
        auto_mode = "on" if args.auto_post_worker else "off"
        if args.from_orchestrator:
            auto_mode += "（--from-orchestrator 下由总控收尾，不递归调用）"
        print(f"auto_post_worker: {auto_mode}")
        return 0

    if args.from_orchestrator:
        print("[INFO] --from-orchestrator：父进程正持有调度锁，本轮跳过锁冲突检查。")
        if args.auto_post_worker:
            print("[NOTE] --from-orchestrator 下不递归调用 post-worker，收尾请交给 cycle_orchestrator.py 总控。")

    before_snapshot = repo_snapshot(root)
    run_log_path = root / RUN_LOG_REL_PATH
    run_log_before = count_lines(run_log_path)
    started_at = datetime.now(timezone.utc).isoformat()

    print(f"=== Worker Runner 启动（adapter={args.adapter}, input_mode={args.input_mode}）===")
    print("argv: " + json.dumps(command, ensure_ascii=False))
    print(f"daily_budget: {state['used']}/{state['cap']}（本次计划最多 {state['planned']} 仓）")

    try:
        rc, stdout, stderr, elapsed, timed_out = execute_child(
            root,
            command,
            input_mode=args.input_mode,
            prompt_text=prompt_text or "",
            timeout=args.timeout,
        )
    except OSError as exc:
        print(f"[ERROR] 无法启动外部 CLI：{exc}", file=sys.stderr)
        return 1

    if stdout:
        sys.stdout.write(stdout if stdout.endswith("\n") else stdout + "\n")
    if stderr:
        sys.stderr.write(stderr if stderr.endswith("\n") else stderr + "\n")

    after_snapshot = repo_snapshot(root)
    detected = detected_repos_done(before_snapshot, after_snapshot)
    new_run_log_lines = count_lines(run_log_path) - run_log_before

    meta = {
        "started_at": started_at,
        "root": str(root),
        "adapter": args.adapter,
        "input_mode": args.input_mode,
        "timeout": args.timeout,
        "prompt_file": str(prompt_path),
        "argv": command,
    }
    log_path = None
    try:
        log_path = write_run_log(
            root / "ops" / "launchd" / "logs",
            meta,
            stdout,
            stderr,
            rc,
            elapsed,
            detected,
            timed_out,
        )
    except OSError as exc:
        print(f"[WARN] 运行日志写入失败：{exc}", file=sys.stderr)

    print(f"[INFO] 子进程退出码：{rc}，耗时 {elapsed:.1f}s，检测到新增/更新深读仓：{detected}，新增运行日志行：{new_run_log_lines}")
    if timed_out:
        print(f"[TIMEOUT] 已超过 {args.timeout}s，子进程已被 terminate/kill，退出码 124。")
    if log_path is not None:
        print(f"[INFO] 运行日志：{log_path}")

    if rc != 0:
        return rc

    if not args.auto_post_worker:
        return 0
    if args.from_orchestrator:
        return 0

    if detected > 0 or new_run_log_lines > 0:
        print(f"[INFO] --auto-post-worker：调用 cycle_orchestrator.py --mode post-worker --repos-done {detected}")
        orchestrator = root / "scripts" / "cycle_orchestrator.py"
        post = subprocess.run(
            [sys.executable, str(orchestrator), "--mode", "post-worker", "--repos-done", str(detected)],
            cwd=str(root),
            check=False,
        )
        if post.returncode != 0:
            print(f"[ERROR] 自动收尾失败（exit={post.returncode}），请手动运行：")
            print(f"  python3 scripts/cycle_orchestrator.py --mode post-worker --repos-done {detected}")
            return post.returncode
        print("[OK] 自动收尾完成。")
    else:
        print("[SKIP] --auto-post-worker：未检测到新增仓卡或新运行日志，跳过自动收尾。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
