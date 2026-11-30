#!/usr/bin/env python3
"""生命周期管理入口，支持扫描、运行态瘦身和 Brain 批准的淘汰。"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from github_api import atomic_save_json, atomic_write_text, prune_etag_cache, safe_trash_file
from lifecycle_scan import DB_DIR, MEMORY_DIR, ROOT, load_json, load_jsonl_raw, run_scan


def run_gc_runtime() -> dict:
    """清理纯运行态膨胀（0 知识损失）：瘦身 etag_cache、滚动压缩 run_log、裁剪 30 天外人物信号。"""
    policy = load_json(DB_DIR / "lifecycle_policy.json", default={})
    caps = policy.get("capacity_caps") or {}
    bp_cfg = policy.get("builder_pruning") or {}

    ttl_days = int(caps.get("etag_cache_ttl_days", 14))
    max_bytes = int(float(caps.get("etag_cache_max_mb", 2.0)) * 1024 * 1024)
    log_cap = int(caps.get("run_log_active_lines_max", 60))
    sig_window = int(bp_cfg.get("signal_window_days", 30))

    summary = {}

    # 1. 瘦身 memory/etag_cache.json
    etag_path = MEMORY_DIR / "etag_cache.json"
    if etag_path.exists():
        before_bytes = etag_path.stat().st_size
        raw_cache = load_json(etag_path, default={})
        cleaned, stats = prune_etag_cache(raw_cache, ttl_days=ttl_days, max_bytes=max_bytes)
        atomic_save_json(etag_path, cleaned)
        after_bytes = etag_path.stat().st_size
        stats["bytes_before"] = before_bytes
        stats["bytes_after"] = after_bytes
        summary["etag_cache"] = stats
        print(
            f"[OK] ETag 缓存瘦身完成：{before_bytes / 1024:.1f} KB -> {after_bytes / 1024:.1f} KB"
            f"（条目 {stats['entries_before']} -> {stats['entries_after']}，移除大体积/一次性端点 {stats['removed_forbidden']} 条）"
        )

    # 2. 滚动压缩 memory/run_log.jsonl（超 60 行按月聚合入 run_log_rollup.json 后截断）
    log_path = MEMORY_DIR / "run_log.jsonl"
    rows = load_jsonl_raw(log_path)
    if len(rows) > log_cap:
        overflow = rows[:-log_cap]
        keep = rows[-log_cap:]
        rollup_path = MEMORY_DIR / "run_log_rollup.json"
        rollup = load_json(rollup_path, default={"months": {}})
        months = rollup.setdefault("months", {})
        for row in overflow:
            ym = str(row.get("timestamp") or "unknown")[:7]
            m = months.setdefault(ym, {"runs": 0, "repos_deep_read": 0, "repos_checked": 0, "modes": {}})
            m["runs"] += 1
            m["repos_deep_read"] += int(row.get("repos_deep_read") or 0)
            m["repos_checked"] += int(row.get("repos_checked") or 0)
            mode = row.get("mode", "unknown")
            m["modes"][mode] = m["modes"].get(mode, 0) + 1
        rollup["updated_at"] = datetime.now(timezone.utc).isoformat()
        atomic_save_json(rollup_path, rollup)

        atomic_write_text(log_path, "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in keep))
        summary["run_log_rolled_up"] = len(overflow)
        print(f"[OK] 运行日志已滚动压缩：归档 {len(overflow)} 行至 memory/run_log_rollup.json，保留最近 {len(keep)} 行。")
    else:
        summary["run_log_rolled_up"] = 0

    # 3. 清理 builders_index.json 中超过 30 天的过期信号
    builders_path = DB_DIR / "builders_index.json"
    builders_idx = load_json(builders_path, default={"items": {}})
    cutoff = (datetime.now(timezone.utc) - timedelta(days=sig_window)).strftime("%Y-%m-%d")
    trimmed = 0
    for b in (builders_idx.get("items") or {}).values():
        sigs = b.get("recent_signals_30d") or []
        kept_sigs = [s for s in sigs if str(s.get("observed_at") or "0000-00-00")[:10] >= cutoff]
        if len(kept_sigs) != len(sigs):
            trimmed += len(sigs) - len(kept_sigs)
            b["recent_signals_30d"] = kept_sigs
    if trimmed > 0:
        atomic_save_json(builders_path, builders_idx)
        print(f"[OK] 已裁剪 {trimmed} 条超过 {sig_window} 天的人物信号。")
    summary["trimmed_builder_signals"] = trimmed
    return summary


def trash_approved_file(path: Path, directory: Path) -> None:
    """只把指定目录下的普通文件移入系统废纸篓（或跨平台隔离回收目录），失败则停止本次清理。"""
    safe_trash_file(path, directory, fallback_trash_root=MEMORY_DIR / ".trash")


def run_apply_approved(clean_legacy_prompts: bool = False) -> int:
    """
    执行 Brain 已批准的淘汰，文件移入系统废纸篓（强门禁：必须已在 db/tombstones.json 立碑且完成提纯或显式签字无提纯价值）。
    同时安全清理不关联任何活跃仓且超期不活跃的 B 级人物。
    """
    policy = load_json(DB_DIR / "lifecycle_policy.json", default={})
    hard_cfg = policy.get("hard_purge_triggers") or {}
    repos_path = DB_DIR / "repos_index.json"
    builders_path = DB_DIR / "builders_index.json"
    tomb_path = DB_DIR / "tombstones.json"

    repos_idx = load_json(repos_path, default={"items": {}})
    builders_idx = load_json(builders_path, default={"items": {}})
    tombstones = load_json(tomb_path, default={"items": {}})
    tomb_items = tombstones.get("items") or {}
    tomb_lower = {k.lower(): (k, v) for k, v in tomb_items.items() if isinstance(v, dict)}

    require_tomb = bool(hard_cfg.get("require_tombstone_before_delete", True))
    require_distill = bool(hard_cfg.get("require_distill_or_explicit_no_value", True))

    deleted_repos = []
    blocked_repos = []
    items = repos_idx.get("items") or {}

    for full_name in list(items.keys()):
        item = items[full_name]
        if item.get("lifecycle_state") != "purge_approved":
            continue
        tomb_pair = tomb_lower.get(full_name.lower())
        if require_tomb and not tomb_pair:
            print(f"[BLOCKED] 拒绝删除 {full_name}：尚未在 db/tombstones.json 立碑（违背「先提纯、后立碑、再删除」铁律）。")
            blocked_repos.append(full_name)
            continue
        if require_distill and tomb_pair:
            _, t_entry = tomb_pair
            has_reason = bool(str(t_entry.get("reason") or "").strip())
            has_distill = bool(t_entry.get("distilled_to"))
            explicit_no_val = t_entry.get("no_distillable_value") is True
            if not has_reason or not (has_distill or explicit_no_val):
                print(
                    f"[BLOCKED] 拒绝删除 {full_name}：墓碑记录缺少 reason，或既未填 distilled_to 也未显式签署 no_distillable_value=true。"
                )
                blocked_repos.append(full_name)
                continue

        # 卡片移入废纸篓成功后，再移除对应索引。
        card_rel = item.get("card_path") or ""
        if card_rel:
            card_file = ROOT / card_rel
            if card_file.exists():
                trash_approved_file(card_file, DB_DIR / "repos")
        del items[full_name]
        deleted_repos.append(full_name)

        # 同步清理人物库中对该已删仓的近期信号引用
        for b in (builders_idx.get("items") or {}).values():
            b["recent_signals_30d"] = [
                s for s in (b.get("recent_signals_30d") or []) if s.get("repo") != full_name
            ]
        print(f"[OK] 已移出已提纯立碑仓库：{full_name}（卡片与索引已清除）")

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if deleted_repos:
        repos_idx["updated_at"] = today
        atomic_save_json(repos_path, repos_idx)

    scoring_model = load_json(DB_DIR / "scoring_model.json", default={})
    b_multiplier = float(
        (((scoring_model.get("builder_weighting") or {}).get("tiers") or {}).get("B") or {}).get("multiplier", 0.8)
    )

    # 基于同一份生命周期报告执行人物剪枝、A 级超期降级与 archived 想法卡清理
    report = run_scan(print_summary=False)
    b_items = builders_idx.get("items") or {}
    purged_builders = []
    for cand in report.get("builder_purge_candidates") or []:
        login = cand.get("login")
        if login in b_items and not b_items[login].get("manual_lock") and b_items[login].get("tier") == "B":
            del b_items[login]
            purged_builders.append(login)

    demoted_builders = []
    for cand in report.get("builder_demote_candidates") or []:
        login = cand.get("login")
        builder = b_items.get(login)
        if not builder or builder.get("manual_lock") or builder.get("tier") != "A":
            continue
        builder["tier"] = "B"
        builder["weight_multiplier"] = b_multiplier
        builder["demoted_at"] = today
        builder["demote_reason"] = f"inactive_over_{cand.get('inactive_days')}d"
        demoted_builders.append(login)

    if deleted_repos or purged_builders or demoted_builders:
        builders_idx["updated_at"] = today
        atomic_save_json(builders_path, builders_idx)
        if purged_builders:
            print(f"[OK] 已剪枝 {len(purged_builders)} 位超期无活跃关联仓的 B 级人物。")
        if demoted_builders:
            print(
                f"[OK] 已将 {len(demoted_builders)} 位超期 A 级人物降级为 B 级"
                f"（weight_multiplier={b_multiplier}）：{', '.join(demoted_builders)}"
            )

    # 超期 archived 想法卡安全清理：synthesized 仍需 Brain 提纯进 decisions_ledger 后再归档，active 绝不触碰
    ideas_index_path = DB_DIR / "ideas" / "ideas_index.json"
    ideas_idx = load_json(ideas_index_path, default={"items": {}})
    idea_items = ideas_idx.get("items") or {}
    purged_idea_cards = []
    for cand in report.get("idea_graduation_candidates") or []:
        if cand.get("action") != "purge_archived_idea_card":
            continue
        idea_id = cand.get("idea_id") or ""
        idea = idea_items.get(idea_id)
        if not isinstance(idea, dict) or idea.get("status") != "archived":
            continue
        card_rel = idea.get("card_path") or ""
        card_file = (ROOT / card_rel) if card_rel else None
        if card_file and card_file.exists():
            if card_file.parent != DB_DIR / "ideas" or not card_file.name.startswith("20"):
                print(f"[WARN] 想法卡路径不符合 db/ideas/20*.md 规范，跳过清理：{card_rel}")
                continue
            trash_approved_file(card_file, DB_DIR / "ideas")
        del idea_items[idea_id]
        purged_idea_cards.append(idea_id)

    if purged_idea_cards:
        ideas_idx["updated_at"] = today
        atomic_save_json(ideas_index_path, ideas_idx)
        print(f"[OK] 已清理 {len(purged_idea_cards)} 张超期 archived 想法卡并移除索引：{', '.join(purged_idea_cards)}")

    # 可选清理历史一次性旧 Prompt
    removed_prompts = []
    if clean_legacy_prompts:
        for rel in (policy.get("legacy_prompt_cleanup") or {}).get("deprecated_prompts") or []:
            p = ROOT / rel
            if p.exists():
                trash_approved_file(p, ROOT / "prompts")
                removed_prompts.append(rel)
        if removed_prompts:
            print(f"[OK] 已清理历史一次性 Prompt：{', '.join(removed_prompts)}")

    print(
        f"[OK] 批准淘汰执行完毕：移出仓库 {len(deleted_repos)} 个，门禁拦截 {len(blocked_repos)} 个，"
        f"剪枝人物 {len(purged_builders)} 人，A→B 降级 {len(demoted_builders)} 人，"
        f"清理 archived 想法卡 {len(purged_idea_cards)} 张，清理旧 Prompt {len(removed_prompts)} 个。"
    )
    return 1 if blocked_repos else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--scan", action="store_true", help="只读扫描留存分、淘汰候选、磁盘水位与 Brain 触发条件")
    parser.add_argument("--gc-runtime", action="store_true", help="清理运行态膨胀（etag_cache 瘦身、run_log 滚动压缩、过期信号清理）")
    parser.add_argument("--apply-approved", action="store_true", help="执行 Brain 已批准且过提纯立碑门禁的淘汰（文件移入系统废纸篓）")
    parser.add_argument("--clean-legacy-prompts", action="store_true", help="配合 --apply-approved 清理历史一次性旧 Prompt")
    args = parser.parse_args()

    if args.scan and (args.gc_runtime or args.apply_approved or args.clean_legacy_prompts):
        parser.error("--scan 只生成报告，请单独运行。维护命令会自行刷新报告。")
    if args.clean_legacy_prompts and not args.apply_approved:
        parser.error("--clean-legacy-prompts 需要 --apply-approved")

    if not (args.scan or args.gc_runtime or args.apply_approved):
        parser.print_help()
        return

    rc = 0
    if args.gc_runtime:
        run_gc_runtime()
    if args.apply_approved:
        rc = run_apply_approved(clean_legacy_prompts=args.clean_legacy_prompts)
    if args.scan or args.gc_runtime or args.apply_approved:
        run_scan(print_summary=True)
    if rc != 0:
        sys.exit(rc)


if __name__ == "__main__":
    main()
