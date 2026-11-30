#!/usr/bin/env python3
"""评估生命周期并原子更新 memory/lifecycle_report.json。"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

from github_api import atomic_save_json

ROOT = Path(__file__).resolve().parent.parent
DB_DIR = ROOT / "db"
INSIGHTS_DIR = DB_DIR / "insights"
IDEAS_DIR = DB_DIR / "ideas"
MEMORY_DIR = ROOT / "memory"


def load_json(path: Path, default=None):
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        if default is None:
            raise
        return default
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path} 第 {exc.lineno} 行的 JSON 无效") from exc


def load_jsonl_raw(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows


def days_since_date(date_str: str | None, now: datetime) -> int:
    if not date_str:
        return 999
    try:
        dt = datetime.strptime(str(date_str)[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
        return max(0, (now - dt).days)
    except ValueError:
        return 999


def strip_code_fences(text: str) -> str:
    return re.sub(r"```[\s\S]*?```", "", text)


def count_insight_entries() -> dict[str, int]:
    counts: dict[str, int] = {}
    for fname, prefix in (
        ("patterns.md", "PAT-"),
        ("anti_patterns.md", "ANTI-"),
        ("trend_shifts.md", "SHIFT-"),
    ):
        p = INSIGHTS_DIR / fname
        if not p.exists():
            counts[fname] = 0
            continue
        body = strip_code_fences(p.read_text(encoding="utf-8"))
        counts[fname] = len(re.findall(rf"^###\s+{re.escape(prefix)}\d+", body, flags=re.M))
    dec_path = ROOT / "private" / "decisions_ledger.md"
    if dec_path.exists():
        body = strip_code_fences(dec_path.read_text(encoding="utf-8"))
        counts["decisions_ledger.md"] = len(re.findall(r"^###\s+DEC-\d+", body, flags=re.M))
    else:
        counts["decisions_ledger.md"] = 0
    return counts


def compute_active_trend_tags(builders_idx: dict, scoring_model: dict, now: datetime) -> set[str]:
    tc_cfg = (scoring_model.get("builder_weighting") or {}).get("trend_cluster") or {}
    window_days = int(tc_cfg.get("window_days", 30))
    threshold = float(tc_cfg.get("min_unique_builder_weight_sum", 6.0))
    cutoff = (now - timedelta(days=window_days)).strftime("%Y-%m-%d")

    tag_builders: dict[str, dict[str, float]] = {}
    for login, b in (builders_idx.get("items") or {}).items():
        mult = float(b.get("weight_multiplier", 1.0))
        for sig in b.get("recent_signals_30d") or []:
            if str(sig.get("observed_at") or "0000-00-00")[:10] < cutoff:
                continue
            for t in sig.get("tags") or []:
                tag_builders.setdefault(t, {})[login] = mult

    return {tag for tag, bmap in tag_builders.items() if sum(bmap.values()) >= threshold}


def build_repo_idea_priority_map(ideas_idx: dict, idea_matches: dict) -> dict[str, str]:
    rank = {"P0": 0, "P1": 1, "P2": 2}
    best_pri: dict[str, str] = {}

    def record(full_name: str, pri: str) -> None:
        if not full_name:
            return
        cur = best_pri.get(full_name)
        if cur is None or rank.get(pri, 9) < rank.get(cur, 9):
            best_pri[full_name] = pri

    for idea in (ideas_idx.get("items") or {}).values():
        if idea.get("status") == "archived":
            continue
        pri = idea.get("priority", "P2")
        for m in idea.get("matched_repos") or []:
            record(m.get("full_name", ""), pri)

    for idea_rep in idea_matches.get("ideas") or []:
        if idea_rep.get("status") == "archived":
            continue
        pri = idea_rep.get("priority", "P2")
        for m in idea_rep.get("top_matches") or []:
            if float(m.get("fit_score") or 0) >= 50.0:
                record(m.get("full_name", ""), pri)
    return best_pri


def run_scan(print_summary: bool = True) -> dict:
    now = datetime.now(timezone.utc)
    today = now.strftime("%Y-%m-%d")

    policy = load_json(DB_DIR / "lifecycle_policy.json")
    scoring = load_json(DB_DIR / "scoring_model.json")
    seeds = load_json(DB_DIR / "seeds.json")
    repos_idx = load_json(DB_DIR / "repos_index.json")
    builders_idx = load_json(DB_DIR / "builders_index.json")
    ideas_idx = load_json(IDEAS_DIR / "ideas_index.json", default={"items": {}})
    tombstones = load_json(DB_DIR / "tombstones.json", default={"items": {}})
    idea_matches = load_json(MEMORY_DIR / "idea_matches.json", default={"ideas": []})
    frontier = load_json(MEMORY_DIR / "research_frontier.json", default={})
    run_logs = load_jsonl_raw(MEMORY_DIR / "run_log.jsonl")

    caps = policy.get("capacity_caps") or {}
    ret_cfg = policy.get("retention_scoring") or {}
    hard_cfg = policy.get("hard_purge_triggers") or {}
    bp_cfg = policy.get("builder_pruning") or {}
    idea_cfg = policy.get("idea_lifecycle") or {}
    bt_cfg = policy.get("brain_triggers") or {}
    cb_cfg = policy.get("circuit_breakers") or {}

    idea_pts = ret_cfg.get("idea_priority_points") or {"P0": 40, "P1": 28, "P2": 15}
    graph_pts = ret_cfg.get("graph_anchor_points") or {"active_seed": 20, "hidden_gem_in_grace": 15, "active_trend_cluster": 10}
    fresh_pts = ret_cfg.get("freshness_points") or {"within_30d": 10, "within_60d": 5, "over_60d": 0}
    thresh = ret_cfg.get("thresholds") or {}
    keep_min = float(thresh.get("keep_min_score", 55.0))
    watch_min = float(thresh.get("watch_min_score", 40.0))
    new_grace_days = int(thresh.get("new_repo_grace_days", 14))
    gem_grace_days = int(thresh.get("hidden_gem_grace_days", 45))
    stale_days = int(thresh.get("stale_days_threshold", 45))
    exempt_flags = set(hard_cfg.get("exempt_skipped_flags") or ["metrics_proxy_missing", "opendigger_missing"])

    seed_names = {s.get("full_name", "") for s in seeds.get("seed_repos") or []}
    trend_tags = compute_active_trend_tags(builders_idx, scoring, now)
    repo_idea_map = build_repo_idea_priority_map(ideas_idx, idea_matches)

    repo_assessments = []
    active_repo_names: set[str] = set()
    distill_pending = []
    purge_approved = []
    recalibrate_first = []

    for full_name, item in (repos_idx.get("items") or {}).items():
        status = item.get("status", "indexed")
        lifecycle_state = item.get("lifecycle_state", "")
        flags = set(item.get("data_flags") or [])
        snap = item.get("snapshot") or {}
        last_read_days = days_since_date(snap.get("last_read_at") or snap.get("last_checked_at"), now)
        repo_score = float(item.get("repo_score") or 0.0)
        linked_pri = repo_idea_map.get(full_name)
        is_seed = full_name in seed_names
        tags = set(item.get("tags") or [])

        if status in ("indexed", "hidden_gem_queue"):
            active_repo_names.add(full_name)

        # R1: 需求锚定分 (0~40)
        r_idea = float(idea_pts.get(linked_pri, 0)) if linked_pri else 0.0
        # R2: 生态质量分 (0~30)
        r_eco = round(min(30.0, max(0.0, repo_score * 0.30)), 1)
        # R3: 标杆/趋势簇锚点分 (0~20)
        if is_seed and status != "archived" and "upstream_archived" not in flags:
            r_graph = float(graph_pts.get("active_seed", 20))
        elif status == "hidden_gem_queue" and last_read_days <= gem_grace_days:
            r_graph = float(graph_pts.get("hidden_gem_in_grace", 15))
        elif tags & trend_tags:
            r_graph = float(graph_pts.get("active_trend_cluster", 10))
        else:
            r_graph = 0.0
        # R4: 近期演化鲜度 (0~10)
        if last_read_days <= 30:
            r_fresh = float(fresh_pts.get("within_30d", 10))
        elif last_read_days <= 60:
            r_fresh = float(fresh_pts.get("within_60d", 5))
        else:
            r_fresh = float(fresh_pts.get("over_60d", 0))

        retention_score = round(min(100.0, r_idea + r_eco + r_graph + r_fresh), 1)
        reasons = []
        action = "keep"

        if lifecycle_state == "purge_approved":
            action = "purge_approved"
            reasons.append("brain_purge_approved")
        elif hard_cfg.get("purge_upstream_archived", True) and (status == "archived" or "upstream_archived" in flags):
            action = "distill_pending"
            reasons.append("upstream_archived")
        elif hard_cfg.get("purge_superseded_or_killed", True) and (
            lifecycle_state in ("superseded", "killed") or bool(item.get("superseded_by"))
        ):
            action = "distill_pending"
            reasons.append("superseded_or_killed")
        elif (
            hard_cfg.get("purge_low_score_skipped", True)
            and status == "skipped"
            and repo_score < float(hard_cfg.get("skipped_max_score", 55.0))
            and not linked_pri
        ):
            if flags & exempt_flags:
                action = "recalibrate_first"
                reasons.append("skipped_with_missing_metrics_artifact")
            else:
                action = "distill_pending"
                reasons.append("low_score_skipped_unlinked")
        elif not is_seed and last_read_days > stale_days and not linked_pri and retention_score < watch_min:
            action = "distill_pending"
            reasons.append("stale_low_retention")
        elif retention_score >= keep_min or last_read_days <= new_grace_days:
            action = "keep"
        elif retention_score >= watch_min:
            action = "watch"
            reasons.append("mid_retention_watch")
        else:
            action = "watch" if is_seed else "distill_pending"
            reasons.append("low_retention_score")

        rec = {
            "full_name": full_name,
            "status": status,
            "is_seed": is_seed,
            "repo_score": repo_score,
            "linked_idea_priority": linked_pri,
            "days_since_read": last_read_days,
            "retention_score": retention_score,
            "retention_breakdown": {
                "idea": r_idea,
                "eco": r_eco,
                "graph": r_graph,
                "fresh": r_fresh,
            },
            "recommended_action": action,
            "reasons": reasons,
            "card_exists": bool(item.get("card_path")) and (ROOT / item.get("card_path", "")).exists(),
        }
        repo_assessments.append(rec)

    # 容量挤出检查（活跃仓超过 active_repo_cards_max 时按留存分从低到高补提淘汰候选）
    cards_cap = int(caps.get("active_repo_cards_max", 40))
    if len(active_repo_names) > cards_cap:
        overflow = len(active_repo_names) - cards_cap
        evictable = [
            r for r in repo_assessments
            if r["full_name"] in active_repo_names
            and r["recommended_action"] in ("keep", "watch")
            and r["linked_idea_priority"] != "P0"
            and r["days_since_read"] > new_grace_days
        ]
        evictable.sort(key=lambda r: (r["retention_score"], -r["days_since_read"]))
        for r in evictable[:overflow]:
            r["recommended_action"] = "distill_pending"
            r["reasons"].append("capacity_evicted")

    for r in repo_assessments:
        if r["recommended_action"] == "distill_pending":
            distill_pending.append(r)
        elif r["recommended_action"] == "purge_approved":
            purge_approved.append(r)
        elif r["recommended_action"] == "recalibrate_first":
            recalibrate_first.append(r)

    repo_assessments.sort(key=lambda r: (r["recommended_action"] != "distill_pending", r["retention_score"]))

    # 人物库剪枝评估
    protect_tiers = set(bp_cfg.get("protect_tiers") or ["S"])
    protect_lock = bool(bp_cfg.get("protect_manual_lock", True))
    demote_a_days = int(bp_cfg.get("demote_a_inactive_days", 90))
    purge_b_days = int(bp_cfg.get("purge_b_inactive_days", 60))
    sig_window = int(bp_cfg.get("signal_window_days", 30))
    sig_cutoff = (now - timedelta(days=sig_window)).strftime("%Y-%m-%d")

    builder_purge_candidates = []
    builder_demote_candidates = []
    stale_signals_count = 0

    for login, b in (builders_idx.get("items") or {}).items():
        sigs = b.get("recent_signals_30d") or []
        stale_signals_count += sum(1 for s in sigs if str(s.get("observed_at") or "0000-00-00")[:10] < sig_cutoff)
        tier = b.get("tier", "B")
        if tier in protect_tiers or (protect_lock and b.get("manual_lock")):
            continue
        linked_active = any(r in active_repo_names for r in (b.get("core_repos") or [])) or any(
            s.get("repo") in active_repo_names for s in sigs
        )
        if linked_active:
            continue
        latest_obs = max([str(s.get("observed_at") or "")[:10] for s in sigs] + [str(b.get("last_checked_at") or "")[:10]])
        inactive_days = days_since_date(latest_obs, now)
        if tier == "B" and inactive_days >= purge_b_days:
            builder_purge_candidates.append({"login": login, "tier": tier, "inactive_days": inactive_days})
        elif tier == "A" and inactive_days >= demote_a_days:
            builder_demote_candidates.append({"login": login, "tier": tier, "inactive_days": inactive_days})

    # 想法卡毕业评估
    syn_days = int(idea_cfg.get("synthesized_distill_after_days", 14))
    arc_days = int(idea_cfg.get("archived_purge_after_days", 7))
    idea_graduation_candidates = []
    for idea_id, idea in (ideas_idx.get("items") or {}).items():
        st = idea.get("status")
        age = days_since_date(idea.get("updated_at") or idea.get("created_at"), now)
        if st == "synthesized" and age >= syn_days:
            idea_graduation_candidates.append({"idea_id": idea_id, "title": idea.get("title"), "status": st, "age_days": age, "action": "distill_to_decisions_ledger_and_archive"})
        elif st == "archived" and age >= arc_days:
            idea_graduation_candidates.append({"idea_id": idea_id, "title": idea.get("title"), "status": st, "age_days": age, "action": "purge_archived_idea_card"})

    # 磁盘、缓存、日志与历史一次性 Prompt 体检
    etag_path = MEMORY_DIR / "etag_cache.json"
    etag_bytes = etag_path.stat().st_size if etag_path.exists() else 0
    etag_cap_bytes = int(float(caps.get("etag_cache_max_mb", 2.0)) * 1024 * 1024)
    run_log_lines = len(run_logs)
    run_log_cap = int(caps.get("run_log_active_lines_max", 60))
    builders_total = len(builders_idx.get("items") or {})
    builders_cap = int(caps.get("builders_max", 120))
    repo_cards_on_disk = len(list((DB_DIR / "repos").glob("*.md"))) if (DB_DIR / "repos").exists() else 0

    deprecated_prompts = [
        rel for rel in ((policy.get("legacy_prompt_cleanup") or {}).get("deprecated_prompts") or [])
        if (ROOT / rel).exists()
    ]

    # 计算 6 项 Brain 自动唤醒触发标志
    last_brain_ts = frontier.get("last_brain_maintenance_at")
    if not last_brain_ts:
        brain_modes = {"brain_synthesis", "brain_maintenance", "brain_intake_and_decompose"}
        brain_logs = [r for r in run_logs if r.get("mode") in brain_modes]
        last_brain_ts = brain_logs[-1].get("timestamp") if brain_logs else None

    days_since_brain = days_since_date(last_brain_ts, now)
    new_cards_since_brain = 0
    if last_brain_ts:
        for r in run_logs:
            if str(r.get("timestamp") or "") > str(last_brain_ts):
                new_cards_since_brain += int(r.get("repos_deep_read") or 0)
    else:
        new_cards_since_brain = sum(int(r.get("repos_deep_read") or 0) for r in run_logs)

    proposed_branches = [
        b for b in (frontier.get("extension_branches") or [])
        if b.get("status") == "proposed"
    ]
    p0_ready_ideas = [
        m["idea_id"] for m in (idea_matches.get("ideas") or [])
        if m.get("priority") == "P0"
        and not m.get("has_brain_verdict")
        and float(m.get("coverage_pct") or 0) >= float(bt_cfg.get("p0_ready_coverage_pct", 60.0))
    ]
    cb_state = frontier.get("circuit_breaker") or {}

    brain_trigger_flags = []
    if new_cards_since_brain >= int(bt_cfg.get("new_cards_since_last_brain", 8)):
        brain_trigger_flags.append(f"new_cards_threshold({new_cards_since_brain}>={bt_cfg.get('new_cards_since_last_brain', 8)})")
    if len(proposed_branches) >= int(bt_cfg.get("proposed_extensions_min", 3)):
        brain_trigger_flags.append(f"proposed_extensions_waiting({len(proposed_branches)})")
    if len(distill_pending) >= int(bt_cfg.get("purge_candidates_min", 3)):
        brain_trigger_flags.append(f"purge_candidates_waiting({len(distill_pending)})")
    if p0_ready_ideas:
        brain_trigger_flags.append(f"p0_ready_for_synthesis({','.join(p0_ready_ideas)})")
    if days_since_brain >= int(bt_cfg.get("days_since_last_brain", 7)):
        brain_trigger_flags.append(f"maintenance_overdue({days_since_brain}d)")
    if (len(active_repo_names) / max(1, cards_cap)) >= float(cb_cfg.get("pause_p2_when_repo_cap_ratio", 0.9)):
        brain_trigger_flags.append(f"capacity_limit_reached({len(active_repo_names)}/{cards_cap})")
    if cb_state.get("open") or int(cb_state.get("consecutive_strict_failures") or 0) >= int(bt_cfg.get("consecutive_gate_failures", 2)):
        brain_trigger_flags.append("circuit_breaker_open")

    report = {
        "generated_at": now.isoformat(),
        "date": today,
        "policy_version": policy.get("version", "2.0.0"),
        "health_summary": {
            "active_repo_cards": len(active_repo_names),
            "repo_cards_on_disk": repo_cards_on_disk,
            "active_repo_cards_max": cards_cap,
            "builders_total": builders_total,
            "builders_max": builders_cap,
            "tombstones_count": len(tombstones.get("items") or {}),
            "insights_entries": count_insight_entries(),
            "etag_cache_bytes": etag_bytes,
            "etag_cache_cap_bytes": etag_cap_bytes,
            "etag_cache_bloated": etag_bytes > etag_cap_bytes,
            "run_log_lines": run_log_lines,
            "run_log_cap": run_log_cap,
            "run_log_needs_rollup": run_log_lines > run_log_cap,
            "stale_builder_signals_count": stale_signals_count,
            "deprecated_prompts_present": deprecated_prompts,
        },
        "brain_trigger_flags": brain_trigger_flags,
        "brain_maintenance_recommended": len(brain_trigger_flags) > 0,
        "metrics_since_last_brain": {
            "last_brain_maintenance_at": last_brain_ts,
            "days_since_brain": days_since_brain,
            "new_cards_since_brain": new_cards_since_brain,
            "proposed_extensions_count": len(proposed_branches),
            "p0_ready_for_synthesis": p0_ready_ideas,
        },
        "distill_pending": distill_pending,
        "purge_approved": purge_approved,
        "recalibrate_first": recalibrate_first,
        "builder_purge_candidates": builder_purge_candidates,
        "builder_demote_candidates": builder_demote_candidates,
        "idea_graduation_candidates": idea_graduation_candidates,
        "repo_assessments": repo_assessments,
    }
    atomic_save_json(MEMORY_DIR / "lifecycle_report.json", report)

    if print_summary:
        h = report["health_summary"]
        print("=" * 68)
        print("  GitHub Trend Radar v2.0 — 生命周期健康度与本机防膨胀体检")
        print("=" * 68)
        print(f"• 活跃仓容量    : {h['active_repo_cards']} / {h['active_repo_cards_max']}（磁盘卡片 {h['repo_cards_on_disk']} 份，已立碑 {h['tombstones_count']} 条）")
        print(f"• 人物库容量    : {h['builders_total']} / {h['builders_max']}（可剪枝 B 级 {len(builder_purge_candidates)} 人，过期信号 {stale_signals_count} 条）")
        print(f"• 提纯知识库    : {h['insights_entries']}")
        print(
            f"• ETag 缓存体积 : {h['etag_cache_bytes'] / (1024 * 1024):.2f} MB / {h['etag_cache_cap_bytes'] / (1024 * 1024):.1f} MB"
            + (" [WARN: 超限，建议运行 --gc-runtime]" if h["etag_cache_bloated"] else " [OK]")
        )
        print(f"• 运行日志行数  : {h['run_log_lines']} / {h['run_log_cap']}")
        print(f"• 待提纯淘汰仓  : {len(distill_pending)} 个（已批准待删 {len(purge_approved)} 个，待口径校准 {len(recalibrate_first)} 个）")
        for r in distill_pending[:8]:
            print(f"    - {r['full_name']} | status={r['status']} | retention={r['retention_score']} | reasons={', '.join(r['reasons'])}")
        for r in recalibrate_first[:5]:
            print(f"    - [先校准口径] {r['full_name']} | reasons={', '.join(r['reasons'])}")
        if deprecated_prompts:
            print(f"• 可退役旧 Prompt: {len(deprecated_prompts)} 个（{', '.join(deprecated_prompts)}）")
        print(
            f"• Brain 唤醒标志 : {', '.join(brain_trigger_flags) if brain_trigger_flags else '暂未触发（无需立即唤醒 Brain）'}"
        )
        print("=" * 68)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--scan", action="store_true", required=True, help="评估资产并更新报告")
    parser.parse_args()
    run_scan()
