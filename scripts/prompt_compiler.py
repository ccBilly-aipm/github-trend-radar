#!/usr/bin/env python3
"""
GitHub Trend Radar v2.0 — 研究前沿状态机与动态提示词编译器
零第三方依赖（兼容 macOS Python 3.9+），支持：
  1. 维护 memory/research_frontier.json（滑动窗口裁剪、延伸深度硬上限、收敛判定、Brain 触发标志）
  2. 将 prompts/templates/ 模板 + 实时研究状态自动编译为 3 个固定路径的活提示词：
     - prompts/runtime/worker_next_run.md      （定时任务 / 便宜模型固定入口）
     - prompts/runtime/brain_next_run.md       （Codex 常驻维护与提纯淘汰固定入口）
     - prompts/runtime/architect_audit_packet.md（规则架构师定期回访体检报告包）
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from github_api import atomic_save_json, atomic_write_text

ROOT = Path(__file__).resolve().parent.parent
DB_DIR = ROOT / "db"
MEMORY_DIR = ROOT / "memory"
PROMPTS_DIR = ROOT / "prompts"
TEMPLATES_DIR = PROMPTS_DIR / "templates"
RUNTIME_DIR = PROMPTS_DIR / "runtime"
FRONTIER_PATH = MEMORY_DIR / "research_frontier.json"
ACTIVE_BRANCH_STATUSES = ("proposed", "approved", "auto_eligible", "running")
CLOSED_BRANCH_STATUSES = ("converged", "pruned")


def load_json(path: Path, default=None):
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return default


def load_jsonl(path: Path, limit: int = 20) -> list[dict]:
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
    return rows[-limit:]


def init_or_sync_frontier() -> dict:
    now = datetime.now(timezone.utc)
    today = now.strftime("%Y-%m-%d")

    policy = load_json(DB_DIR / "lifecycle_policy.json", default={})
    repos_idx = load_json(DB_DIR / "repos_index.json", default={"items": {}})
    ideas_idx = load_json(DB_DIR / "ideas" / "ideas_index.json", default={"items": {}, "user_focus_themes": []})
    lifecycle = load_json(MEMORY_DIR / "lifecycle_report.json", default={})
    run_logs = load_jsonl(MEMORY_DIR / "run_log.jsonl", limit=30)

    caps = policy.get("capacity_caps") or {}
    pe_cfg = policy.get("prompt_evolution") or {}
    max_recent = int(caps.get("frontier_recent_repos_max", 15))
    max_disc = int(caps.get("frontier_discoveries_max", 12))
    max_branches = int(caps.get("frontier_active_branches_max", 8))
    max_depth = int(pe_cfg.get("max_extension_depth", 2))
    max_zero_gain = int(pe_cfg.get("max_zero_gain_repos_per_branch", 2))

    frontier = load_json(FRONTIER_PATH)
    if not frontier:
        # 首次启动：优先按本地仓库卡最新写入时间排序初始化工作记忆窗口，确保刚读完的新仓排在最前
        def card_mtime(item: dict) -> float:
            rel = item.get("card_path") or ""
            p = ROOT / rel if rel else None
            try:
                return p.stat().st_mtime if p and p.exists() else 0.0
            except OSError:
                return 0.0

        seed_recent = []
        for fn, item in sorted(
            (repos_idx.get("items") or {}).items(),
            key=lambda kv: (card_mtime(kv[1]), float(kv[1].get("repo_score") or 0)),
            reverse=True,
        ):
            if item.get("status") in ("indexed", "hidden_gem_queue"):
                seed_recent.append({
                    "full_name": fn,
                    "read_at": (item.get("snapshot") or {}).get("last_read_at") or today,
                    "score": item.get("repo_score"),
                    "tags": item.get("tags") or [],
                    "takeaway": item.get("one_liner", ""),
                    "source_mission": "recent_indexed_pool",
                })
        frontier = {
            "_schema_version": "2.0.0",
            "cycle_number": 1,
            "updated_at": now.isoformat(),
            "last_brain_maintenance_at": (lifecycle.get("metrics_since_last_brain") or {}).get("last_brain_maintenance_at"),
            "circuit_breaker": {
                "open": False,
                "consecutive_strict_failures": 0,
                "reason": "",
            },
            "daily_worker_reads": {
                "date": today,
                "count": 0,
            },
            "current_focus_themes": ideas_idx.get("user_focus_themes") or [],
            "recently_researched": seed_recent[:max_recent],
            "key_discoveries": [],
            "extension_branches": [],
            "recent_pitfalls": [
                "严禁把 A 仓的 Issue/PR 编号写进 B 仓卡片（跨仓串扰会直接触发 --strict FAIL）。",
                "标签严格 2~4 个且必须来自 db/taxonomy.json 的 canonical_tags，且正文第 2/3 节须有事实依据。",
                "若 OpenDigger 返回 404，必须回退 GitHub API 拉取近 30 天真实提交者与 Issue/PR，不得直接判 0 分。",
            ],
            "brain_trigger_flags": lifecycle.get("brain_trigger_flags") or [],
        }
    else:
        frontier["updated_at"] = now.isoformat()
        frontier["current_focus_themes"] = ideas_idx.get("user_focus_themes") or frontier.get("current_focus_themes") or []

        # 刷新日预算计数日期
        dwr = frontier.setdefault("daily_worker_reads", {"date": today, "count": 0})
        if dwr.get("date") != today:
            dwr["date"] = today
            dwr["count"] = 0

        # 同步最近 Brain 维护时间
        brain_modes = {"brain_synthesis", "brain_maintenance", "brain_intake_and_decompose"}
        brain_logs = [r for r in run_logs if r.get("mode") in brain_modes]
        if brain_logs:
            latest_brain_ts = brain_logs[-1].get("timestamp")
            if latest_brain_ts and str(latest_brain_ts) > str(frontier.get("last_brain_maintenance_at") or ""):
                frontier["last_brain_maintenance_at"] = latest_brain_ts

        # 滑动窗口裁剪 + 深度上限与自动收敛治理
        recent = frontier.get("recently_researched") or []
        # 去重（保留最新）
        seen_r: set[str] = set()
        dedup_recent = []
        for entry in recent:
            fn = (entry.get("full_name") or "").lower()
            if fn and fn not in seen_r:
                seen_r.add(fn)
                dedup_recent.append(entry)
        frontier["recently_researched"] = dedup_recent[:max_recent]

        # 未提纯优先留在工作记忆，同组内按 observed_at 倒序（最新在前）
        discs = frontier.get("key_discoveries") or []
        discs.sort(key=lambda d: str(d.get("observed_at") or ""), reverse=True)
        discs.sort(key=lambda d: bool(d.get("distilled")))
        frontier["key_discoveries"] = discs[:max_disc]

        # 延伸分支硬上限与自动收敛检查
        active_idea_ids = {
            iid for iid, idea in (ideas_idx.get("items") or {}).items()
            if idea.get("status") not in ("synthesized", "archived")
        }
        p0_idea_ids = {
            iid for iid, idea in (ideas_idx.get("items") or {}).items()
            if idea.get("priority") == "P0" and idea.get("status") in ("active", "exploring")
        }
        branches = frontier.get("extension_branches") or []
        active_branches = []
        closed_branches = []
        for br in branches:
            depth = int(br.get("depth") or 1)
            br["depth"] = min(depth, max_depth)
            budget = int(br.get("budget_repos") or pe_cfg.get("branch_repo_budget", 3))
            consumed = int(br.get("repos_consumed") or 0)
            zero_gain = int(br.get("zero_gain_streak") or 0)
            parent = br.get("parent_idea_id") or ""

            if br.get("status") in ACTIVE_BRANCH_STATUSES:
                if parent and parent not in active_idea_ids and parent.startswith("idea-"):
                    br["status"] = "converged"
                    br["close_reason"] = "parent_idea_closed"
                elif consumed >= budget:
                    br["status"] = "converged"
                    br["close_reason"] = "budget_exhausted"
                elif zero_gain >= max_zero_gain:
                    br["status"] = "converged"
                    br["close_reason"] = "zero_marginal_gain"
                elif (
                    br.get("status") == "proposed"
                    and depth <= int(pe_cfg.get("auto_eligible_max_depth", 1))
                    and parent in p0_idea_ids
                    and br.get("targets_uncovered_must") is True
                ):
                    br["status"] = "auto_eligible"
                    br["budget_repos"] = min(budget, int(pe_cfg.get("auto_eligible_budget", 2)))

            if br.get("status") in ACTIVE_BRANCH_STATUSES:
                active_branches.append(br)
            elif br.get("status") in CLOSED_BRANCH_STATUSES:
                br.setdefault("closed_at", now.isoformat())
                closed_branches.append(br)
        closed_branches.sort(key=lambda branch: branch["closed_at"], reverse=True)
        frontier["extension_branches"] = active_branches[:max_branches] + closed_branches[:max_branches]

        if lifecycle:
            frontier["brain_trigger_flags"] = lifecycle.get("brain_trigger_flags") or []

    atomic_save_json(FRONTIER_PATH, frontier)
    return frontier


def render_template(template_name: str, replacements: dict[str, str], fallback: str) -> str:
    tpl_path = TEMPLATES_DIR / template_name
    text = tpl_path.read_text(encoding="utf-8") if tpl_path.exists() else fallback
    for k, v in replacements.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def format_worker_prompt(frontier: dict, policy: dict, missions_data: dict, idea_matches: dict, tombstones: dict) -> str:
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    pe_cfg = policy.get("prompt_evolution") or {}
    batch_size = int(pe_cfg.get("worker_batch_size", 5))
    daily_cap = int(pe_cfg.get("worker_daily_repo_cap", 15))
    dwr = frontier.get("daily_worker_reads") or {"count": 0}
    remaining_daily = max(0, daily_cap - int(dwr.get("count") or 0))
    effective_batch = min(batch_size, remaining_daily) if remaining_daily > 0 else 0

    cb = frontier.get("circuit_breaker") or {}
    if cb.get("open"):
        breaker_banner = f"> **[CIRCUIT BREAKER OPEN]** 系统已熔断（原因：{cb.get('reason') or '连续门禁失败'}）。**本轮禁止继续建卡**，请立即退出并通知 Brain / 架构师排查！"
    elif effective_batch == 0:
        breaker_banner = f"> **[DAILY CAP REACHED]** 今日已完成 {dwr.get('count', 0)}/{daily_cap} 仓达到每日上限，本轮 0-Token 静默退出。"
    elif not (missions_data.get("missions") or []):
        breaker_banner = "> **[QUEUE EMPTY]** 当前 `memory/worker_missions.json` 无待处理任务，本轮 0-Token 静默退出，禁止强行凑仓。"
    else:
        breaker_banner = f"> **[READY]** 熔断器关闭，今日剩余预算 `{remaining_daily}/{daily_cap}` 仓；本轮严格执行前 **`{effective_batch}`** 个任务。"

    themes_md = "\n".join(f"- {t}" for t in (frontier.get("current_focus_themes") or [])) or "- （尚未填充个人关注主线）"

    recent_lines = []
    for r in (frontier.get("recently_researched") or [])[:10]:
        tags = ", ".join(r.get("tags") or [])
        recent_lines.append(f"- `{r.get('full_name')}`（{r.get('read_at')} | 分数 {r.get('score')} | `{tags}`）：{r.get('takeaway', '')[:110]}")
    recent_md = "\n".join(recent_lines) or "- （暂无近期研究记录）"

    disc_lines = []
    for d in (frontier.get("key_discoveries") or [])[:8]:
        mark = "已提纯" if d.get("distilled") else "待提纯"
        src = ", ".join(d.get("source_repos") or [])
        disc_lines.append(f"- [{mark}] **{d.get('title', '发现')}**（来源 `{src}`）：{d.get('summary', '')}")
    disc_md = "\n".join(disc_lines) or "- （本轮重点观察新读仓库间是否出现共性架构原语或反常识痛点，并写回 `memory/research_frontier.json` 的 `key_discoveries`）"

    ext_lines = []
    for br in frontier.get("extension_branches") or []:
        if br.get("status") not in ACTIVE_BRANCH_STATUSES:
            continue
        ext_lines.append(
            f"- `{br.get('branch_id')}` [状态 `{br.get('status')}` | 深度 `{br.get('depth')}/2` | 预算 `{br.get('repos_consumed', 0)}/{br.get('budget_repos', 2)}`]：{br.get('question', '')}"
        )
    ext_md = "\n".join(ext_lines) or "- （当前无活跃延伸分支；如本轮深读发现关键子问题或高频被提及的高价值竞品，可在 `memory/research_frontier.json` 追加 `status='proposed'` 分支供 Brain 审批）"

    missions = (missions_data.get("missions") or [])[:max(1, effective_batch)] if effective_batch > 0 else []
    mission_lines = []
    for idx, m in enumerate(missions, 1):
        mission_lines.append(
            f"{idx}. **`{m.get('full_name')}`**（`{m.get('mission_type')}` | Stars: {m.get('stars', '?')} | 预估分: {m.get('prelim_score') or m.get('estimated_score') or '?'}）\n"
            f"   - 链接：{m.get('url')}\n"
            f"   - 任务目标：{m.get('reason')}\n"
            f"   - 简介：{(m.get('description') or m.get('focus') or '（无简介）')[:160]}"
        )
    missions_md = "\n".join(mission_lines) or "- （无待执行任务）"

    tomb_names = sorted((tombstones.get("items") or {}).keys())[:25]
    tomb_md = ", ".join(f"`{n}`" for n in tomb_names) if tomb_names else "（当前暂无立碑仓库）"
    pitfalls_md = "\n".join(f"- {p}" for p in (frontier.get("recent_pitfalls") or []))

    # 汇总当前仍有缺口的 P0/P1 想法
    gap_lines = []
    for idea in idea_matches.get("ideas") or []:
        if idea.get("priority") in ("P0", "P1") and idea.get("uncovered_modules"):
            mods = "、".join(m.get("name", "") for m in idea.get("uncovered_modules")[:3])
            gap_lines.append(f"- [{idea.get('priority')}] **{idea.get('title')}**（当前覆盖率 {idea.get('coverage_pct')}%）→ 缺口：{mods}")
    gaps_md = "\n".join(gap_lines) or "- （所有 P0/P1 想法核心模块已基本覆盖，可重点消费种子重读或冷门深挖）"

    replacements = {
        "GENERATED_AT": now_str,
        "CYCLE_NUMBER": str(frontier.get("cycle_number", 1)),
        "BREAKER_BANNER": breaker_banner,
        "EFFECTIVE_BATCH": str(effective_batch),
        "FOCUS_THEMES": themes_md,
        "UNCOVERED_GAPS": gaps_md,
        "RECENTLY_RESEARCHED": recent_md,
        "KEY_DISCOVERIES": disc_md,
        "EXTENSION_BRANCHES": ext_md,
        "BATCH_MISSIONS": missions_md,
        "TOMBSTONE_LIST": tomb_md,
        "RECENT_PITFALLS": pitfalls_md,
    }
    fallback = "# Worker Next Run ({{GENERATED_AT}})\n\n{{BREAKER_BANNER}}\n\n{{BATCH_MISSIONS}}\n"
    return render_template("worker_loop_template.md", replacements, fallback)


def format_brain_prompt(frontier: dict, lifecycle: dict, idea_matches: dict, run_logs: list[dict]) -> str:
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    flags = lifecycle.get("brain_trigger_flags") or frontier.get("brain_trigger_flags") or []
    flags_md = "\n".join(f"- `{f}`" for f in flags) if flags else "- （当前为计划内例行维护，未命中异常告警）"

    h = lifecycle.get("health_summary") or {}
    health_md = (
        f"- 活跃仓库卡：`{h.get('active_repo_cards', '?')} / {h.get('active_repo_cards_max', 40)}`（磁盘文件 `{h.get('repo_cards_on_disk', '?')}` 份，已立碑 `{h.get('tombstones_count', 0)}` 条）\n"
        f"- 人物库水位：`{h.get('builders_total', '?')} / {h.get('builders_max', 120)}`（可剪枝 B 级 `{len(lifecycle.get('builder_purge_candidates') or [])}` 人）\n"
        f"- 提纯知识库：`{h.get('insights_entries', {})}`\n"
        f"- ETag 缓存：`{float(h.get('etag_cache_bytes') or 0) / (1024 * 1024):.2f} MB`（上限 `{float(h.get('etag_cache_cap_bytes') or 2097152) / (1024 * 1024):.1f} MB`）｜日志：`{h.get('run_log_lines', 0)} / {h.get('run_log_cap', 60)}` 行"
    )

    # 待提纯并审批淘汰清单
    purge_lines = []
    for r in lifecycle.get("distill_pending") or []:
        purge_lines.append(
            f"- **`{r['full_name']}`**（status=`{r['status']}` | RepoScore=`{r['repo_score']}` | RetentionScore=`{r['retention_score']}` | 触发原因：`{', '.join(r.get('reasons') or [])}`）"
        )
    for r in lifecycle.get("recalibrate_first") or []:
        purge_lines.append(
            f"- **[先校准口径勿直接删]** `{r['full_name']}`（触发原因：`{', '.join(r.get('reasons') or [])}`）"
        )
    purge_md = "\n".join(purge_lines) or "- （本轮无强制待淘汰仓库，可顺手检查 `watch` 档仓库是否已有上位替代）"

    # 待审批延伸分支
    prop_lines = []
    for br in frontier.get("extension_branches") or []:
        if br.get("status") in ACTIVE_BRANCH_STATUSES:
            prop_lines.append(
                f"- `{br.get('branch_id')}` [{br.get('status')}]（父想法 `{br.get('parent_idea_id')}` | 深度 `{br.get('depth')}`）：{br.get('question')} | 检索词：`{br.get('search_queries')}`"
            )
        elif br.get("status") == "converged" and not br.get("conclusion"):
            prop_lines.append(
                f"- `{br.get('branch_id')}` [converged]（已读 {br.get('repos_consumed', 0)} 仓，待记录裁决）：{br.get('question')}"
            )
    prop_md = "\n".join(prop_lines) or "- （当前无待审批延伸分支；可根据最新发现主动提出 1~2 条深度=1 的精准延伸问题）"

    # 未提纯的新发现
    disc_lines = []
    for d in frontier.get("key_discoveries") or []:
        if not d.get("distilled"):
            disc_lines.append(f"- **{d.get('title', '未命名发现')}**（来源 `{', '.join(d.get('source_repos') or [])}`）：{d.get('summary', '')}")
    disc_md = "\n".join(disc_lines) or "- （工作记忆中暂无未提纯发现，请直接抽检最近新增的 `db/repos/*.md` 提炼 V1~V4 知识）"

    # 想法收口进度
    idea_lines = []
    for m in idea_matches.get("ideas") or []:
        top_names = ", ".join(f"`{x['full_name']}`({x['fit_score']})" for x in (m.get("top_matches") or [])[:3]) or "暂无高匹配"
        verdict_flag = "已收口" if m.get("has_brain_verdict") else "**待出 brain_verdict**"
        idea_lines.append(f"- [{m.get('priority')}] **{m.get('title')}**（覆盖率 {m.get('coverage_pct')}% | {verdict_flag}）：{top_names}")
    ideas_md = "\n".join(idea_lines) or "- （尚未录入活跃想法）"

    log_lines = [f"- `{r.get('timestamp', '')}` `{r.get('mode', '')}`：{r.get('summary', '')[:120]}" for r in run_logs[-5:]]
    logs_md = "\n".join(log_lines) or "- （无运行日志）"

    replacements = {
        "GENERATED_AT": now_str,
        "TRIGGER_FLAGS": flags_md,
        "HEALTH_SUMMARY": health_md,
        "PURGE_CANDIDATES": purge_md,
        "PROPOSED_BRANCHES": prop_md,
        "UNDISTILLED_DISCOVERIES": disc_md,
        "IDEAS_PROGRESS": ideas_md,
        "RECENT_LOGS": logs_md,
    }
    fallback = "# Brain Maintenance Run ({{GENERATED_AT}})\n\n{{HEALTH_SUMMARY}}\n\n{{PURGE_CANDIDATES}}\n"
    return render_template("brain_maintenance_template.md", replacements, fallback)


def format_architect_packet(frontier: dict, lifecycle: dict, scoring: dict, policy: dict, run_logs: list[dict], tombstones: dict) -> str:
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    h = lifecycle.get("health_summary") or {}
    cb = frontier.get("circuit_breaker") or {}

    mode_counts: dict[str, int] = {}
    total_deep_reads = 0
    degraded_runs = 0
    for r in run_logs:
        m = r.get("mode", "unknown")
        mode_counts[m] = mode_counts.get(m, 0) + 1
        total_deep_reads += int(r.get("repos_deep_read") or 0)
        if r.get("patrol_status") not in (None, "ok"):
            degraded_runs += 1

    telemetry_md = (
        f"- 规则版本：`scoring_model={scoring.get('version')}` | `lifecycle_policy={policy.get('version')}`\n"
        f"- 近期日志统计（最近 {len(run_logs)} 次运行）：累计深读 `{total_deep_reads}` 仓，降级/限流次数 `{degraded_runs}`，各模式分布 `{mode_counts}`\n"
        f"- 熔断器状态：`open={cb.get('open', False)}`（连续严格门禁失败 `{cb.get('consecutive_strict_failures', 0)}` 次）\n"
        f"- 资产容量水位：活跃仓 `{h.get('active_repo_cards', 0)}/{h.get('active_repo_cards_max', 40)}`，磁盘卡 `{h.get('repo_cards_on_disk', 0)}`，人物 `{h.get('builders_total', 0)}/{h.get('builders_max', 120)}`，墓碑 `{h.get('tombstones_count', 0)}`\n"
        f"- 提纯知识库产出：`{h.get('insights_entries', {})}`\n"
        f"- 本机缓存与日志：`etag_cache={float(h.get('etag_cache_bytes') or 0)/1024:.1f} KB`（超限=`{h.get('etag_cache_bloated')}`），`run_log={h.get('run_log_lines', 0)}/{h.get('run_log_cap', 60)}`，历史冗余 Prompt `{len(h.get('deprecated_prompts_present') or [])}` 个"
    )

    # 留存分分布（前 5 与末 5）
    assessments = lifecycle.get("repo_assessments") or []
    bottom_lines = [
        f"- `{r['full_name']}`：Retention=`{r['retention_score']}` | RepoScore=`{r['repo_score']}` | action=`{r['recommended_action']}` | reasons=`{r['reasons']}`"
        for r in assessments[:8]
    ]
    bottom_md = "\n".join(bottom_lines) or "- （暂无评估数据）"

    tomb_reasons: dict[str, int] = {}
    for t in (tombstones.get("items") or {}).values():
        rs = t.get("reason", "unknown")
        tomb_reasons[rs] = tomb_reasons.get(rs, 0) + 1
    tomb_md = json.dumps(tomb_reasons, ensure_ascii=False) if tomb_reasons else "（尚无已立碑淘汰仓）"

    ext_summary = json.dumps(frontier.get("extension_branches") or [], ensure_ascii=False, indent=2)

    replacements = {
        "GENERATED_AT": now_str,
        "TELEMETRY_SUMMARY": telemetry_md,
        "LOWEST_RETENTION_REPOS": bottom_md,
        "TOMBSTONE_STATS": tomb_md,
        "EXTENSION_BRANCHES_JSON": ext_summary,
        "BRAIN_TRIGGERS": ", ".join(lifecycle.get("brain_trigger_flags") or []) or "none",
    }
    fallback = "# Architect System Audit Packet ({{GENERATED_AT}})\n\n{{TELEMETRY_SUMMARY}}\n"
    return render_template("architect_audit_template.md", replacements, fallback)


def compile_all() -> dict:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    frontier = init_or_sync_frontier()
    policy = load_json(DB_DIR / "lifecycle_policy.json", default={})
    scoring = load_json(DB_DIR / "scoring_model.json", default={})
    missions_data = load_json(MEMORY_DIR / "worker_missions.json", default={"missions": []})
    idea_matches = load_json(MEMORY_DIR / "idea_matches.json", default={"ideas": []})
    lifecycle = load_json(MEMORY_DIR / "lifecycle_report.json", default={})
    tombstones = load_json(DB_DIR / "tombstones.json", default={"items": {}})
    run_logs = load_jsonl(MEMORY_DIR / "run_log.jsonl", limit=30)

    worker_md = format_worker_prompt(frontier, policy, missions_data, idea_matches, tombstones)
    brain_md = format_brain_prompt(frontier, lifecycle, idea_matches, run_logs)
    audit_md = format_architect_packet(frontier, lifecycle, scoring, policy, run_logs, tombstones)

    atomic_write_text(RUNTIME_DIR / "worker_next_run.md", worker_md)
    atomic_write_text(RUNTIME_DIR / "brain_next_run.md", brain_md)
    atomic_write_text(RUNTIME_DIR / "architect_audit_packet.md", audit_md)

    print("[OK] 动态提示词已编译更新（固定路径，内容按研究前沿与生命周期自动演化）：")
    print(f"  • Worker 固定入口   : {RUNTIME_DIR / 'worker_next_run.md'}")
    print(f"  • Brain  固定入口   : {RUNTIME_DIR / 'brain_next_run.md'}")
    print(f"  • Architect 体检包  : {RUNTIME_DIR / 'architect_audit_packet.md'}")
    return frontier


def reset_circuit_breaker() -> None:
    frontier = init_or_sync_frontier()
    frontier["circuit_breaker"] = {"open": False, "consecutive_strict_failures": 0, "reason": ""}
    atomic_save_json(FRONTIER_PATH, frontier)
    print("[OK] 熔断器已手动重置关闭。")


def main():
    parser = argparse.ArgumentParser(description="GitHub Trend Radar v2.0 — 研究前沿状态机与动态提示词编译器")
    parser.add_argument("--compile", action="store_true", help="同步研究前沿并编译 3 个固定路径动态提示词")
    parser.add_argument("--reset-circuit-breaker", action="store_true", help="人工排查修复后手动关闭熔断器")
    args = parser.parse_args()

    if args.reset_circuit_breaker:
        reset_circuit_breaker()
    if args.compile or not args.reset_circuit_breaker:
        compile_all()


if __name__ == "__main__":
    main()
