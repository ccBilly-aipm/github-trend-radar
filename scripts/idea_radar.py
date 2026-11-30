#!/usr/bin/env python3
"""
GitHub Trend Radar — 高阶大脑（Codex）↔ 便宜执行层（Flash）确定性桥接引擎
零第三方依赖（兼容 macOS Python 3.9+），支持：
  1. --init-ideas     : 安全初始化私有想法索引 db/ideas/ideas_index.json（已受 .gitignore 保护）
  2. --validate-ideas : 校验 Codex 写入的 ideas_index.json 与想法卡结构、标准标签与检索词质量
  3. --match          : 0 Token 本地匹配（想法 × 已入库仓 × 人物权重），计算模块覆盖率与能力缺口
  4. --search-gaps    : 针对未覆盖的能力模块调用 GitHub Search API 检索候选仓并过滤刷榜/噪音
  5. --build-missions : 合并所有待处理来源生成统一优先级派单队列 memory/worker_missions.json
  6. --status         : 一屏输出「大脑-引擎-执行层」全景水位与精确下一步指令
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

from github_api import (
    GitHubAccessError,
    atomic_save_json,
    github_get_json,
    github_token_for_run,
    load_active_tombstones,
    prune_etag_cache,
)

ROOT = Path(__file__).resolve().parent.parent
DB_DIR = ROOT / "db"
IDEAS_DIR = DB_DIR / "ideas"
IDEAS_INDEX_PATH = IDEAS_DIR / "ideas_index.json"
MEMORY_DIR = ROOT / "memory"
PRIVATE_DIR = ROOT / "private"

VALID_IDEA_STATUSES = {"active", "exploring", "synthesized", "archived"}
VALID_IDEA_PRIORITIES = {"P0", "P1", "P2"}
VALID_MODULE_PRIORITIES = {"must", "should", "nice"}
PRIORITY_RANK = {"P0": 0, "P1": 1, "P2": 2}
GAP_MISSION_RANK = {"P0": 10, "P1": 11, "P2": 14}
EXTENSION_MISSION_RANK = 12
MODULE_WEIGHT = {"must": 3.0, "should": 2.0, "nice": 1.0}
VAGUE_QUERY_TERMS = {"ai", "llm", "agent", "agents", "tool", "tools", "project", "framework", "best", "open source"}
STOP_WORDS = {
    "the", "and", "for", "with", "from", "that", "this", "using", "based", "into",
    "open", "source", "github", "repo", "tool", "tools", "system", "platform",
}


def load_json(path: Path, default=None):
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data):
    atomic_save_json(path, data)


def load_canonical_tags() -> tuple[set[str], dict[str, str]]:
    taxonomy = load_json(DB_DIR / "taxonomy.json", default={})
    canonical: set[str] = set()
    for d in taxonomy.get("domains", {}).values():
        canonical.update(d.get("canonical_tags", []))
    return canonical, taxonomy.get("aliases", {})


def tokenize(text: str) -> set[str]:
    if not text:
        return set()
    tokens = re.findall(r"[a-z0-9][a-z0-9_-]{1,}", text.lower())
    out = set()
    for tok in tokens:
        if tok not in STOP_WORDS:
            out.add(tok)
        if "-" in tok or "_" in tok:
            for part in re.split(r"[-_]", tok):
                if len(part) >= 2 and part not in STOP_WORDS:
                    out.add(part)
    return out


def init_ideas_index() -> None:
    IDEAS_DIR.mkdir(parents=True, exist_ok=True)
    if IDEAS_INDEX_PATH.exists():
        print(f"[INFO] 私有想法索引已存在，未覆盖：{IDEAS_INDEX_PATH}")
        return
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    initial = {
        "_schema_version": "1.0.0",
        "updated_at": today,
        "user_focus_themes": [],
        "items": {},
    }
    save_json(IDEAS_INDEX_PATH, initial)
    print(f"[OK] 已初始化私有想法索引（已由 .gitignore 隔离）：{IDEAS_INDEX_PATH}")


def validate_ideas(strict: bool = False) -> bool:
    if not IDEAS_INDEX_PATH.exists():
        print("[INFO] 尚未创建 db/ideas/ideas_index.json（可运行 --init-ideas 或交给 Codex 使用 prompts/brain_01_codex_intake_and_decompose.md 填充），跳过想法校验。")
        return True

    try:
        ideas_idx = load_json(IDEAS_INDEX_PATH)
    except json.JSONDecodeError as exc:
        print(f"[FAIL] db/ideas/ideas_index.json JSON 格式错误: {exc}")
        return False

    if not isinstance(ideas_idx, dict) or not isinstance(ideas_idx.get("items"), dict):
        print("[FAIL] db/ideas/ideas_index.json 缺少顶层 items 字典")
        return False

    canonical, aliases = load_canonical_tags()
    ok = True
    warnings = 0
    items = ideas_idx.get("items", {})

    required_fields = ["id", "title", "status", "priority", "summary", "target_tags", "capability_modules"]

    for key, idea in items.items():
        if not isinstance(idea, dict):
            print(f"[FAIL] 想法 {key} 不是有效对象")
            ok = False
            continue

        missing = [f for f in required_fields if f not in idea]
        if missing:
            print(f"[FAIL] 想法 {key} 缺少必填字段: {missing}")
            ok = False

        if idea.get("id") != key:
            print(f"[FAIL] 想法 key='{key}' 与字段 id='{idea.get('id')}' 不一致")
            ok = False

        status = idea.get("status")
        if status not in VALID_IDEA_STATUSES:
            print(f"[FAIL] 想法 {key} 的 status='{status}' 非法（允许值: {sorted(VALID_IDEA_STATUSES)}）")
            ok = False

        priority = idea.get("priority")
        if priority not in VALID_IDEA_PRIORITIES:
            print(f"[FAIL] 想法 {key} 的 priority='{priority}' 非法（允许值: {sorted(VALID_IDEA_PRIORITIES)}）")
            ok = False

        t_tags = idea.get("target_tags") or []
        bad_tags = [t for t in t_tags if t not in canonical]
        if bad_tags:
            hints = [f"{t}->{aliases[t]}" for t in bad_tags if t in aliases]
            hint_str = f"（建议归并: {', '.join(hints)}）" if hints else ""
            print(f"[FAIL] 想法 {key} 包含非标准 target_tags: {bad_tags}{hint_str}")
            ok = False
        if not (2 <= len(t_tags) <= 5):
            print(f"[WARN] 想法 {key} 的 target_tags 数量为 {len(t_tags)}（建议 2~5 个）")
            warnings += 1

        non_goals = idea.get("non_goals") or []
        if status != "archived" and len(non_goals) < 2:
            print(f"[WARN] 想法 {key} 的 non_goals 少于 2 条，便宜模型搜索时容易跑偏")
            warnings += 1

        modules = idea.get("capability_modules") or []
        if not isinstance(modules, list) or not modules:
            print(f"[FAIL] 想法 {key} 必须至少包含 1 个 capability_modules")
            ok = False
        else:
            for idx, mod in enumerate(modules, 1):
                m_name = mod.get("name") or f"module#{idx}"
                m_pri = mod.get("priority")
                if m_pri not in VALID_MODULE_PRIORITIES:
                    print(f"[FAIL] 想法 {key} 模块 '{m_name}' 的 priority='{m_pri}' 非法")
                    ok = False
                m_tags = mod.get("tags") or []
                bad_m_tags = [t for t in m_tags if t not in canonical]
                if bad_m_tags:
                    hints = [f"{t}->{aliases[t]}" for t in bad_m_tags if t in aliases]
                    hint_str = f"（建议归并: {', '.join(hints)}）" if hints else ""
                    print(f"[FAIL] 想法 {key} 模块 '{m_name}' 包含非标准标签: {bad_m_tags}{hint_str}")
                    ok = False
                queries = mod.get("search_queries") or []
                if not queries:
                    print(f"[WARN] 想法 {key} 模块 '{m_name}' 缺少 search_queries，将无法自动扩搜")
                    warnings += 1
                else:
                    for q in queries:
                        q_tokens = tokenize(q)
                        if not q_tokens or q_tokens.issubset(VAGUE_QUERY_TERMS):
                            print(f"[WARN] 想法 {key} 模块 '{m_name}' 检索词过于宽泛: '{q}'")
                            warnings += 1

        card_rel = idea.get("card_path") or ""
        if card_rel:
            card_path = ROOT / card_rel
            if not card_path.exists():
                level = "FAIL" if strict else "WARN"
                print(f"[{level}] 想法 {key} 指向的卡片文件不存在: {card_rel}")
                warnings += 1
                if strict:
                    ok = False

    if not ok:
        print(f"[FAIL] 想法锚点校验未通过（warnings={warnings}）")
        return False

    print(f"[OK] 想法锚点校验通过：共 {len(items)} 条想法，warnings={warnings}。")
    return True


def score_repo_for_module(repo: dict, module: dict, idea_exclude: set[str]) -> float:
    full_name = (repo.get("full_name") or "").lower()
    if "awesome-" in full_name:
        return 0.0

    repo_tags = set(repo.get("tags") or [])
    one_liner = (repo.get("one_liner") or "").lower()
    hay_text = f"{full_name} {one_liner} {' '.join(repo_tags)}"
    hay_tokens = tokenize(hay_text)

    mod_excludes = {e.lower() for e in (module.get("exclude_terms") or [])} | idea_exclude
    if any(ex and ex in full_name for ex in mod_excludes):
        return 0.0

    mod_tags = set(module.get("tags") or [])
    tag_score = 0.0
    if mod_tags:
        overlap = len(mod_tags & repo_tags)
        tag_score = (overlap / len(mod_tags)) * 60.0

    query_tokens: set[str] = set()
    for q in module.get("search_queries") or []:
        query_tokens.update(tokenize(q))
    kw_score = 0.0
    if query_tokens:
        kw_hits = len(query_tokens & hay_tokens)
        kw_score = min(25.0, (kw_hits / max(1, min(len(query_tokens), 6))) * 25.0)

    if tag_score == 0.0 and kw_score < 8.0:
        return 0.0

    quality_bonus = (float(repo.get("repo_score") or 0.0) / 100.0) * 15.0
    return round(min(100.0, tag_score + kw_score + quality_bonus), 1)


def sync_extension_branch_consumption(frontier: dict | None = None) -> int:
    """把已落盘的延伸分支候选仓同步回预算计数，避免 repos_consumed 长期失真。"""
    frontier_path = MEMORY_DIR / "research_frontier.json"
    if frontier is None:
        frontier = load_json(frontier_path, default=None)
    if not isinstance(frontier, dict):
        return 0
    repos_idx = load_json(DB_DIR / "repos_index.json", default={"items": {}})
    indexed = {name.lower() for name in (repos_idx.get("items") or {})}
    if not indexed:
        return 0

    changed = 0
    for branch in frontier.get("extension_branches") or []:
        if not isinstance(branch, dict):
            continue
        linked: set[str] = set()
        for key in ("consumed_repos", "candidate_repos", "linked_repos"):
            for name in branch.get(key) or []:
                if isinstance(name, str) and name.lower() in indexed:
                    linked.add(name)
        if len(linked) > int(branch.get("repos_consumed") or 0):
            branch["consumed_repos"] = sorted(linked, key=str.lower)
            branch["repos_consumed"] = len(linked)
            changed += 1
    if changed:
        atomic_save_json(frontier_path, frontier)
    return changed


def run_match() -> dict:
    synced = sync_extension_branch_consumption()
    if synced:
        print(f"[OK] 延伸分支预算已同步：更新 {synced} 条分支的 repos_consumed。")
    ideas_idx = load_json(IDEAS_INDEX_PATH, default={"items": {}, "user_focus_themes": []})
    repos_idx = load_json(DB_DIR / "repos_index.json", default={"items": {}})
    prev_matches = load_json(MEMORY_DIR / "idea_matches.json", default={})

    eligible_repos = [
        r for r in repos_idx.get("items", {}).values()
        if r.get("status") in ("indexed", "hidden_gem_queue")
    ]

    idea_results = []
    sorted_ideas = sorted(
        ideas_idx.get("items", {}).values(),
        key=lambda x: (PRIORITY_RANK.get(x.get("priority", "P2"), 9), x.get("id", "")),
    )

    for idea in sorted_ideas:
        if idea.get("status") == "archived":
            continue
        idea_id = idea.get("id", "")
        modules = idea.get("capability_modules") or []
        idea_exclude = {t.lower() for t in (idea.get("exclude_terms") or [])}

        module_reports = []
        repo_agg: dict[str, dict] = {}
        total_weight = 0.0
        covered_weight = 0.0
        uncovered_modules = []

        for mod in modules:
            m_name = mod.get("name", "未命名模块")
            m_pri = mod.get("priority", "should")
            w = MODULE_WEIGHT.get(m_pri, 1.0)
            total_weight += w

            scored_repos = []
            for repo in eligible_repos:
                fit = score_repo_for_module(repo, mod, idea_exclude)
                if fit >= 25.0:
                    scored_repos.append((fit, repo))
                    fn = repo["full_name"]
                    entry = repo_agg.setdefault(fn, {
                        "full_name": fn,
                        "url": repo.get("url", ""),
                        "repo_score": repo.get("repo_score", 0),
                        "status": repo.get("status", "indexed"),
                        "tags": repo.get("tags", []),
                        "one_liner": repo.get("one_liner", ""),
                        "covered_modules": [],
                        "module_scores": {},
                    })
                    entry["module_scores"][m_name] = fit
                    if fit >= 50.0 and m_name not in entry["covered_modules"]:
                        entry["covered_modules"].append(m_name)

            scored_repos.sort(key=lambda x: (x[0], float(x[1].get("repo_score") or 0)), reverse=True)
            best_fit = scored_repos[0][0] if scored_repos else 0.0
            if best_fit >= 55.0:
                cov_status = "covered"
                covered_weight += w
            elif best_fit >= 30.0:
                cov_status = "partial"
                covered_weight += w * 0.5
            else:
                cov_status = "gap"

            mod_rep = {
                "name": m_name,
                "priority": m_pri,
                "tags": mod.get("tags", []),
                "status": cov_status,
                "best_fit": best_fit,
                "top_repos": [
                    {"full_name": r["full_name"], "fit": f, "repo_score": r.get("repo_score")}
                    for f, r in scored_repos[:3]
                ],
                "search_queries": mod.get("search_queries", []),
                "exclude_terms": mod.get("exclude_terms", []),
            }
            module_reports.append(mod_rep)

            if cov_status in ("gap", "partial") and m_pri in ("must", "should"):
                uncovered_modules.append(mod_rep)

        top_matches = []
        for entry in repo_agg.values():
            scores = list(entry["module_scores"].values())
            avg_fit = sum(scores) / max(1, len(scores))
            breadth_bonus = min(15.0, max(0, len(entry["covered_modules"]) - 1) * 7.5)
            overall_fit = round(min(100.0, avg_fit + breadth_bonus), 1)
            top_matches.append({
                "full_name": entry["full_name"],
                "url": entry["url"],
                "fit_score": overall_fit,
                "repo_score": entry["repo_score"],
                "status": entry["status"],
                "tags": entry["tags"],
                "one_liner": entry["one_liner"],
                "covered_modules": entry["covered_modules"],
            })
        top_matches.sort(key=lambda x: (x["fit_score"], float(x.get("repo_score") or 0)), reverse=True)

        coverage_pct = round((covered_weight / total_weight) * 100.0, 1) if total_weight > 0 else 0.0
        idea_results.append({
            "idea_id": idea_id,
            "title": idea.get("title", idea_id),
            "priority": idea.get("priority", "P2"),
            "status": idea.get("status", "active"),
            "summary": idea.get("summary", ""),
            "target_tags": idea.get("target_tags", []),
            "coverage_pct": coverage_pct,
            "module_reports": module_reports,
            "uncovered_modules": uncovered_modules,
            "top_matches": top_matches[:6],
            "has_brain_verdict": bool((idea.get("brain_verdict") or "").strip()),
        })

    # 保留上次搜仓候选（剔除已入库仓）
    indexed_names = set(repos_idx.get("items", {}).keys())
    carried_candidates = [
        c for c in (prev_matches.get("gap_candidates") or [])
        if c.get("full_name") not in indexed_names
    ]

    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "active_ideas_count": len(idea_results),
        "indexed_repos_scanned": len(eligible_repos),
        "user_focus_themes": ideas_idx.get("user_focus_themes", []),
        "ideas": idea_results,
        "gap_candidates": carried_candidates,
        "search_status": prev_matches.get("search_status", "not_run"),
    }
    save_json(MEMORY_DIR / "idea_matches.json", result)
    print(f"[OK] 本地 0-Token 匹配完成：{len(idea_results)} 条活跃想法 × {len(eligible_repos)} 个已入库仓，结果已写入 memory/idea_matches.json")
    return result


def plan_gap_queries(matches: dict, frontier: dict, policy: dict) -> list[dict]:
    """构建缺口/分支扩搜计划，并在截断前保证 must 模块与想法缺口优先。"""
    pe_cfg = policy.get("prompt_evolution") or {}
    max_depth = int(pe_cfg.get("max_extension_depth", 2))
    conv_cov = float(pe_cfg.get("convergence_coverage_pct", 85.0))
    conv_min_m = int(pe_cfg.get("convergence_min_matches", 2))

    query_plan: list[dict] = []
    for idea in matches.get("ideas", []):
        if idea.get("status") == "synthesized":
            continue
        # 收敛停止：覆盖率达标且已有足够高匹配仓，不再继续扩搜浪费额度
        if float(idea.get("coverage_pct") or 0) >= conv_cov and len(idea.get("top_matches") or []) >= conv_min_m:
            continue
        for mod in idea.get("uncovered_modules", []):
            for q in (mod.get("search_queries") or [])[:2]:
                query_plan.append({
                    "idea_id": idea["idea_id"],
                    "idea_title": idea["title"],
                    "idea_priority": idea["priority"],
                    "module_name": mod["name"],
                    "module_priority": mod["priority"],
                    "module_tags": mod.get("tags", []),
                    "query": q,
                    "exclude_terms": [t.lower() for t in (mod.get("exclude_terms") or [])],
                    "source_type": "idea_gap",
                })

    # v2.0 延伸研究分支扩搜：仅对 approved 或 auto_eligible 且未超深度的分支派单
    for branch in frontier.get("extension_branches", []):
        if branch.get("status") not in ("approved", "auto_eligible", "running"):
            continue
        if int(branch.get("depth", 1)) > max_depth:
            continue
        budget_rem = int(branch.get("budget_repos", 2)) - int(branch.get("repos_consumed", 0))
        if budget_rem <= 0:
            continue
        for q in (branch.get("search_queries") or [])[:2]:
            query_plan.append({
                "idea_id": branch.get("parent_idea_id") or branch.get("branch_id", ""),
                "idea_title": f"[延伸分支] {branch.get('question', branch.get('branch_id', ''))[:40]}",
                "idea_priority": "P1",
                "module_name": branch.get("branch_id", "extension"),
                "module_priority": "should",
                "module_tags": branch.get("tags", []),
                "query": q,
                "exclude_terms": ["awesome", "tutorial", "course", "prompt-list"],
                "source_type": "extension_branch",
                "branch_id": branch.get("branch_id", ""),
            })

    # 稳定排序：想法优先级 → must 模块优先 → 想法缺口优先于延伸分支，保证截断前 must 永不被挤掉。
    query_plan.sort(key=lambda item: (
        PRIORITY_RANK.get(item.get("idea_priority", "P2"), 9),
        0 if item.get("module_priority") == "must" else 1,
        0 if item.get("source_type") == "idea_gap" else 1,
    ))
    return query_plan


def run_search_gaps(max_queries: int = 10, per_query: int = 6) -> int:
    matches = run_match()
    repos_idx = load_json(DB_DIR / "repos_index.json", default={"items": {}})
    policy = load_json(DB_DIR / "lifecycle_policy.json", default={})
    frontier = load_json(MEMORY_DIR / "research_frontier.json", default={})
    active_tombstones = load_active_tombstones(DB_DIR)
    indexed_names = {k.lower() for k in repos_idx.get("items", {}).keys()}

    caps = policy.get("capacity_caps") or {}
    gap_cap = int(caps.get("gap_candidates_max", 25))
    query_plan = plan_gap_queries(matches, frontier, policy)

    if not query_plan:
        print("[OK] 当前没有需要扩搜的未覆盖 P0/P1 能力模块（或尚未录入想法）。")
        matches["search_status"] = "no_gaps"
        save_json(MEMORY_DIR / "idea_matches.json", matches)
        return 0

    token = github_token_for_run()
    etag_cache = load_json(MEMORY_DIR / "etag_cache.json", default={})
    cutoff_dt = datetime.now(timezone.utc) - timedelta(days=180)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    candidates: dict[str, dict] = {}
    queries_run = 0
    errors = []
    blocked = None

    for item in query_plan[:max_queries]:
        q_raw = item["query"].strip()
        if not q_raw:
            continue
        q_full = f"{q_raw} fork:false archived:false"
        encoded = urllib.parse.urlencode({
            "q": q_full,
            "sort": "stars",
            "order": "desc",
            "per_page": per_query,
        })
        url = f"https://api.github.com/search/repositories?{encoded}"
        try:
            data, _ = github_get_json(url, token, etag_cache)
            queries_run += 1
        except GitHubAccessError as exc:
            blocked = exc
            errors.append(f"{q_raw}: {exc}")
            print(f"[ERROR] 缺口搜索中止（status={exc.status}，已完成 {queries_run} 条查询）：{exc}")
            break
        except Exception as exc:
            errors.append(f"{q_raw}: {exc}")
            print(f"[ERROR] 搜索 '{q_raw}' 失败: {exc}")
            continue

        for repo in data.get("items", []):
            full_name = repo.get("full_name", "")
            if not full_name or full_name.lower() in indexed_names or full_name.lower() in active_tombstones:
                continue
            if repo.get("fork") or repo.get("archived"):
                continue

            low_name = full_name.lower()
            desc = (repo.get("description") or "")
            low_hay = f"{low_name} {desc.lower()}"
            if "awesome-" in low_name or "awesome " in desc.lower():
                continue
            if any(ex and ex in low_hay for ex in item["exclude_terms"]):
                continue

            stars = int(repo.get("stargazers_count", 0))
            pushed_at = repo.get("pushed_at") or ""
            recent_push = False
            if pushed_at:
                try:
                    pdt = datetime.strptime(pushed_at[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
                    recent_push = pdt >= cutoff_dt
                except ValueError:
                    recent_push = False
            if stars < 30 and not recent_push:
                continue

            # 简单初筛排序分：兼顾活跃度与合理星数，不盲目崇拜高星
            rel_score = (
                (25.0 if recent_push else 0.0)
                + (20.0 if item["idea_priority"] == "P0" else 12.0 if item["idea_priority"] == "P1" else 6.0)
                + (15.0 if item["module_priority"] == "must" else 8.0)
                + min(30.0, (stars ** 0.25) * 4.0)
            )

            existing = candidates.get(full_name)
            link_info = {
                "idea_id": item["idea_id"],
                "idea_title": item["idea_title"],
                "idea_priority": item["idea_priority"],
                "module_name": item["module_name"],
                "module_priority": item["module_priority"],
                "query": q_raw,
            }
            if existing:
                existing["hit_count"] += 1
                existing["prelim_score"] = round(min(100.0, existing["prelim_score"] + 12.0), 1)
                if link_info not in existing["matched_gaps"]:
                    existing["matched_gaps"].append(link_info)
            else:
                candidates[full_name] = {
                    "full_name": full_name,
                    "url": repo.get("html_url", f"https://github.com/{full_name}"),
                    "description": desc,
                    "stars": stars,
                    "forks": int(repo.get("forks_count", 0)),
                    "language": repo.get("language") or "",
                    "pushed_at": pushed_at[:10] if pushed_at else "",
                    "hit_count": 1,
                    "prelim_score": round(min(100.0, rel_score), 1),
                    "top_idea_priority": item["idea_priority"],
                    "matched_gaps": [link_info],
                    "discovered_at": today,
                }

    sorted_cands = sorted(
        candidates.values(),
        key=lambda x: (
            PRIORITY_RANK.get(x["top_idea_priority"], 9),
            x["top_idea_priority"] == "P2" and x["stars"] == 0,
            -x["prelim_score"],
            -x["stars"],
        ),
    )

    matches["gap_candidates"] = sorted_cands[:gap_cap]
    matches["search_status"] = blocked.status if blocked else ("partial_degraded" if errors else "ok")
    matches["search_queries_run"] = queries_run
    matches["search_errors"] = errors
    etag_cache, _ = prune_etag_cache(etag_cache)
    save_json(MEMORY_DIR / "etag_cache.json", etag_cache)
    save_json(MEMORY_DIR / "idea_matches.json", matches)

    if blocked:
        return 2
    print(f"[OK] 缺口搜仓完成：执行 {queries_run} 条查询，过滤后产出 {len(sorted_cands[:gap_cap])} 个高信噪比候选仓（已源头拦截 {len(active_tombstones)} 条墓碑记录）。")
    return 0


def build_worker_missions() -> dict:
    synced_branches = sync_extension_branch_consumption()
    if synced_branches:
        print(f"[OK] 延伸分支预算已同步：更新 {synced_branches} 条分支的 repos_consumed。")
    repos_idx = load_json(DB_DIR / "repos_index.json", default={"items": {}})
    seeds = load_json(DB_DIR / "seeds.json", default={"seed_repos": []})
    policy = load_json(DB_DIR / "lifecycle_policy.json", default={})
    active_tombstones = load_active_tombstones(DB_DIR)
    pending = load_json(MEMORY_DIR / "pending_tasks.json", default={"tasks": []})
    discovered = load_json(MEMORY_DIR / "discovered_candidates.json", default={})
    matches = load_json(MEMORY_DIR / "idea_matches.json", default={"gap_candidates": []})

    caps = policy.get("capacity_caps") or {}
    cb_cfg = policy.get("circuit_breakers") or {}
    pe_cfg = policy.get("prompt_evolution") or {}
    missions_cap = int(caps.get("worker_missions_max", 25))
    repo_cards_max = int(caps.get("active_repo_cards_max", 40))
    pause_p2_ratio = float(cb_cfg.get("pause_p2_when_repo_cap_ratio", 0.9))
    batch_size = int(pe_cfg.get("worker_batch_size", 5))

    seed_tier_map = {s["full_name"]: s.get("tier", "A") for s in seeds.get("seed_repos", [])}
    indexed_items = repos_idx.get("items", {})
    active_cards_count = sum(1 for r in indexed_items.values() if r.get("status") in ("indexed", "hidden_gem_queue"))
    pause_p2 = (active_cards_count / max(1, repo_cards_max)) >= pause_p2_ratio

    seen: set[str] = set()
    missions: list[dict] = []

    # 1. P0_force_deep_read: 大脑显式点名要求源码级深读的仓库
    for full_name, item in indexed_items.items():
        if item.get("force_deep_read") and full_name.lower() not in active_tombstones:
            seen.add(full_name.lower())
            missions.append({
                "mission_type": "P0_force_deep_read",
                "priority_rank": 0,
                "full_name": full_name,
                "url": item.get("url", f"https://github.com/{full_name}"),
                "action": "force_deep_read",
                "reason": "大脑显式标记 force_deep_read=true，需做源码目录级拆解",
                "stars": (item.get("snapshot") or {}).get("stars"),
                "estimated_score": item.get("repo_score"),
            })

    # 2. P0_idea_gap: 直接服务用户 P0/P1/P2 想法能力缺口及已审批延伸分支的候选仓（自动跳过已收敛想法的冗余候选）
    conv_cov = float(pe_cfg.get("convergence_coverage_pct", 85.0))
    conv_min_m = int(pe_cfg.get("convergence_min_matches", 2))
    converged_idea_ids = {
        m.get("idea_id")
        for m in (matches.get("ideas") or [])
        if (
            m.get("status") in ("synthesized", "archived")
            or (
                float(m.get("coverage_pct") or 0) >= conv_cov
                and len(m.get("top_matches") or []) >= conv_min_m
                and not (m.get("uncovered_modules") or [])
            )
        )
    }

    for cand in matches.get("gap_candidates", []):
        fn = cand.get("full_name", "")
        if not fn or fn.lower() in seen or fn in indexed_items or fn.lower() in active_tombstones:
            continue
        gaps = cand.get("matched_gaps") or []
        active_gaps = [
            g for g in gaps
            if str(g.get("idea_title", "")).startswith("[延伸分支]")
            or g.get("idea_id") not in converged_idea_ids
        ]
        if gaps and not active_gaps:
            continue
        seen.add(fn.lower())
        def mission_rank(gap):
            if str(gap.get("idea_title", "")).startswith("[延伸分支]"):
                return EXTENSION_MISSION_RANK
            priority = gap.get("idea_priority") or cand.get("top_idea_priority", "P1")
            return GAP_MISSION_RANK.get(priority, GAP_MISSION_RANK["P2"])

        first_gap = min(active_gaps, key=mission_rank, default={})
        rank = mission_rank(first_gap)
        is_ext = rank == EXTENSION_MISSION_RANK
        missions.append({
            "mission_type": "P1_extension_branch" if is_ext else "P0_idea_gap",
            "priority_rank": rank,
            "full_name": fn,
            "url": cand.get("url", f"https://github.com/{fn}"),
            "action": "extension_branch_read" if is_ext else "idea_gap_read",
            "idea_id": first_gap.get("idea_id", ""),
            "idea_title": first_gap.get("idea_title", ""),
            "target_module": first_gap.get("module_name", ""),
            "reason": f"补齐「{first_gap.get('idea_title', '')}」模块/分支：{first_gap.get('module_name', '')}",
            "stars": cand.get("stars"),
            "prelim_score": cand.get("prelim_score"),
            "description": cand.get("description", ""),
        })

    # 3. P1_seed_patrol: 种子仓或活跃仓初始化/重读闸门触发任务
    patrol_tasks = list(pending.get("tasks", []))
    patrol_tasks.sort(
        key=lambda t: (
            0 if t.get("action") == "reread" else 1,
            0 if (t.get("estimated_score") or {}).get("route") == "daily_must_read" else 1,
            0 if seed_tier_map.get(t.get("full_name", ""), "A") == "S" else 1,
            -(float((t.get("estimated_score") or {}).get("total") or 0)),
            -(int(t.get("stars") or 0)),
        )
    )
    for t in patrol_tasks:
        fn = t.get("full_name", "")
        if not fn or fn.lower() in seen or fn.lower() in active_tombstones:
            continue
        if t.get("action") == "initial_read" and fn in indexed_items:
            continue
        seen.add(fn.lower())
        est = t.get("estimated_score") or {}
        missions.append({
            "mission_type": "P1_seed_patrol",
            "priority_rank": 20,
            "full_name": fn,
            "url": f"https://github.com/{fn}",
            "action": t.get("action", "initial_read"),
            "reasons": t.get("reasons", []),
            "reason": f"仓库巡检（{t.get('action')} | {', '.join(t.get('reasons') or [])}）",
            "stars": t.get("stars"),
            "latest_tag": t.get("latest_tag", ""),
            "associated_builders": t.get("associated_builders", []),
            "estimated_score": est.get("total"),
            "estimated_route": est.get("route"),
            "focus": t.get("focus", ""),
        })

    # 4. P2_hidden_gem: 冷门潜力仓（容量接近上限时自动暂停新 P2 扩张，优先逼迫 Brain GC）
    if not pause_p2:
        for full_name, item in indexed_items.items():
            if item.get("status") == "hidden_gem_queue" and full_name.lower() not in seen and full_name.lower() not in active_tombstones:
                seen.add(full_name.lower())
                missions.append({
                    "mission_type": "P2_hidden_gem",
                    "priority_rank": 30,
                    "full_name": full_name,
                    "url": item.get("url", f"https://github.com/{full_name}"),
                    "action": "deep_mining",
                    "reason": "已进入 hidden_gem_queue，适合闲置 API 做源码深挖",
                    "stars": (item.get("snapshot") or {}).get("stars"),
                    "estimated_score": item.get("repo_score"),
                })

        for cand in discovered.get("new_repos_by_sa_builders", []):
            fn = cand.get("full_name", "")
            if not fn or fn.lower() in seen or fn in indexed_items or fn.lower() in active_tombstones:
                continue
            seen.add(fn.lower())
            missions.append({
                "mission_type": "P2_hidden_gem",
                "priority_rank": 31,
                "full_name": fn,
                "url": cand.get("url", f"https://github.com/{fn}"),
                "action": "deep_mining",
                "reason": f"{cand.get('builder_tier', 'A')}级人物 @{cand.get('builder')} 近期新建原创仓",
                "discovered_by": cand.get("builder"),
            })

        for cand in discovered.get("co_starred_by_multiple_builders", []):
            fn = cand.get("full_name", "")
            if not fn or fn.lower() in seen or fn in indexed_items or fn.lower() in active_tombstones:
                continue
            seen.add(fn.lower())
            b_list = cand.get("builders") or []
            missions.append({
                "mission_type": "P2_hidden_gem",
                "priority_rank": 32,
                "full_name": fn,
                "url": cand.get("url", f"https://github.com/{fn}"),
                "action": "deep_mining",
                "reason": f"多位高权重人物共同 Star（{', '.join('@' + x for x in b_list)}）",
                "discovered_by": b_list,
            })

    missions.sort(key=lambda m: (
        m["priority_rank"],
        m["priority_rank"] == GAP_MISSION_RANK["P2"] and m.get("stars") == 0,
        -float(m.get("prelim_score") or m.get("estimated_score") or 0),
    ))
    missions = missions[:missions_cap]

    counts = {
        "P0_force_deep_read": sum(1 for m in missions if m["mission_type"] == "P0_force_deep_read"),
        "P0_idea_gap": sum(1 for m in missions if m["mission_type"] == "P0_idea_gap"),
        "P1_extension_branch": sum(1 for m in missions if m["mission_type"] == "P1_extension_branch"),
        "P1_seed_patrol": sum(1 for m in missions if m["mission_type"] == "P1_seed_patrol"),
        "P2_hidden_gem": sum(1 for m in missions if m["mission_type"] == "P2_hidden_gem"),
    }

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_missions": len(missions),
        "recommended_batch_size": batch_size,
        "p2_paused_for_capacity": pause_p2,
        "counts_by_type": counts,
        "missions": missions,
    }
    save_json(MEMORY_DIR / "worker_missions.json", payload)
    print(
        f"[OK] 统一派单队列已生成：共 {len(missions)} 条任务（上限 {missions_cap}）"
        f"（点名深读 {counts['P0_force_deep_read']} / 想法缺口 {counts['P0_idea_gap']}"
        f" / 延伸分支 {counts['P1_extension_branch']} / 仓库巡检 {counts['P1_seed_patrol']}"
        f" / 冷门深挖 {counts['P2_hidden_gem']}）"
        + (" [WARN: 活跃仓库接近上限，已暂停 P2 扩张]" if pause_p2 else "")
        + " -> memory/worker_missions.json"
    )
    return payload


def print_status() -> None:
    seeds = load_json(DB_DIR / "seeds.json", default={"seed_repos": []})
    repos_idx = load_json(DB_DIR / "repos_index.json", default={"items": {}})
    builders_idx = load_json(DB_DIR / "builders_index.json", default={"items": {}})
    ideas_idx = load_json(IDEAS_INDEX_PATH, default={"items": {}, "user_focus_themes": []})
    matches = load_json(MEMORY_DIR / "idea_matches.json", default={"ideas": []})
    missions = load_json(MEMORY_DIR / "worker_missions.json", default={"missions": [], "counts_by_type": {}})
    discovered = load_json(MEMORY_DIR / "discovered_candidates.json", default={})

    repo_items = repos_idx.get("items", {})
    builder_items = builders_idx.get("items", {})
    idea_items = ideas_idx.get("items", {})

    indexed_cnt = sum(1 for r in repo_items.values() if r.get("status") == "indexed")
    gem_cnt = sum(1 for r in repo_items.values() if r.get("status") == "hidden_gem_queue")
    force_cnt = sum(1 for r in repo_items.values() if r.get("force_deep_read"))
    tombstones = load_active_tombstones(DB_DIR)
    seed_names = {s["full_name"].lower() for s in seeds.get("seed_repos", [])}
    active_seeds = seed_names - tombstones.keys()
    seed_indexed = len(active_seeds & {name.lower() for name in repo_items})
    tombstoned_seeds = len(seed_names) - len(active_seeds)

    s_cnt = sum(1 for b in builder_items.values() if b.get("tier") == "S")
    a_cnt = sum(1 for b in builder_items.values() if b.get("tier") == "A")
    b_cnt = sum(1 for b in builder_items.values() if b.get("tier") == "B")

    active_ideas = [i for i in idea_items.values() if i.get("status") != "archived"]
    p0_ideas = [i for i in active_ideas if i.get("priority") == "P0"]
    uncovered_must = sum(
        1
        for m in matches.get("ideas", [])
        for mod in m.get("uncovered_modules", [])
        if mod.get("priority") == "must"
    )
    need_verdict = sum(
        1 for m in matches.get("ideas", [])
        if m.get("top_matches") and not m.get("has_brain_verdict")
    )

    c_map = missions.get("counts_by_type") or {}
    has_user_ctx = (PRIVATE_DIR / "user_context.md").exists()

    print("=" * 68)
    print("  GitHub Trend Radar — 三层协同全景状态看板（Brain / Engine / Worker）")
    print("=" * 68)
    print(f"[Layer 1 · 高阶大脑（Codex 私有需求层）]")
    print(f"  • 个人上下文快照 private/user_context.md : {'已就绪' if has_user_ctx else '未填充（建议立刻用 Brain 01 导入）'}")
    print(f"  • 活跃想法锚点 db/ideas/ideas_index.json : {len(active_ideas)} 条（其中 P0: {len(p0_ideas)} 条）")
    print(f"  • 未覆盖必备(must)能力模块               : {uncovered_must} 个 | 待大脑收口想法: {need_verdict} 条")
    print("")
    print(f"[Layer 2 · 确定性引擎 & 情报资产库]")
    print(f"  • 项目库 : 已深读 {indexed_cnt} 仓 | 活跃种子覆盖 {seed_indexed}/{len(active_seeds)}（已立碑 {tombstoned_seeds}）| 冷门池 {gem_cnt} | 点名深读 {force_cnt}")
    print(f"  • 人物库 : 共 {len(builder_items)} 人（S级 {s_cnt} / A级 {a_cnt} / B级 {b_cnt}）")
    print(f"  • 冷门发现 : {'已扫描（新开仓 ' + str(len(discovered.get('new_repos_by_sa_builders', []))) + ' / 共Star ' + str(len(discovered.get('co_starred_by_multiple_builders', []))) + '）' if discovered else '尚未运行 harvest_builders.py --discover-gems'}")
    print("")
    print(f"[Layer 3 · 便宜执行层统一派单队列 memory/worker_missions.json]")
    print(f"  • 待执行总任务 : {missions.get('total_missions', 0)} 条")
    print(
        f"    - P0 点名源码深读 : {c_map.get('P0_force_deep_read', 0)}\n"
        f"    - P0 想法缺口仓   : {c_map.get('P0_idea_gap', 0)}\n"
        f"    - P1 延伸分支仓   : {c_map.get('P1_extension_branch', 0)}\n"
        f"    - P1 种子巡检仓   : {c_map.get('P1_seed_patrol', 0)}\n"
        f"    - P2 冷门深挖仓   : {c_map.get('P2_hidden_gem', 0)}"
    )
    if missions.get("p2_paused_for_capacity"):
        print("  • [WARN] 活跃仓库已接近容量上限，P2 冷门扩张已暂停：请先提纯淘汰、腾出空间再扩库。")
    print("")

    # v2.0 自治健康度与熔断水位（读取生命周期报告与研究前沿状态机）
    lifecycle = load_json(MEMORY_DIR / "lifecycle_report.json", default={})
    frontier = load_json(MEMORY_DIR / "research_frontier.json", default={})
    policy = load_json(DB_DIR / "lifecycle_policy.json", default={})
    caps = policy.get("capacity_caps") or {}
    health = lifecycle.get("health_summary") or {}
    cards_max = int(health.get("active_repo_cards_max") or caps.get("active_repo_cards_max", 40))
    builders_max = int(health.get("builders_max") or caps.get("builders_max", 120))
    cards_used = int(health.get("active_repo_cards", indexed_cnt + gem_cnt))
    builders_used = int(health.get("builders_total", len(builder_items)))
    cb = frontier.get("circuit_breaker") or {}
    cb_text = f"已熔断（{cb.get('reason') or '连续门禁失败'}）" if cb.get("open") else "关闭（正常）"
    flags = lifecycle.get("brain_trigger_flags") or frontier.get("brain_trigger_flags") or []
    print("[v2.0 自治健康度与熔断水位]")
    print(f"  • 活跃仓水位 : {cards_used} / {cards_max} ｜ 人物库 : {builders_used} / {builders_max}")
    print(f"  • 熔断器状态 : {cb_text} ｜ Cycle #{frontier.get('cycle_number', 1)}")
    if lifecycle:
        print(
            f"  • 待提纯淘汰 : {len(lifecycle.get('distill_pending') or [])} 个"
            f"（已批准待删 {len(lifecycle.get('purge_approved') or [])} 个）"
        )
    else:
        print("  • 待提纯淘汰 : 尚未生成本地生命周期报告（可运行 lifecycle_scan.py --scan）")
    print(f"  • Brain 触发标志 : {', '.join(flags) if flags else '未触发'}")
    print("")
    print("[推荐下一步动作]")
    step = 1
    if not active_ideas:
        print(f"  {step}. [给 Codex] 复制 prompts/brain_01_codex_intake_and_decompose.md 发给 Codex，把你近期做的事和想法填进来。")
        step += 1
    elif uncovered_must > 0 and c_map.get("P0_idea_gap", 0) == 0:
        print(f"  {step}. [跑引擎] 运行 python3 scripts/idea_radar.py --search-gaps --build-missions，为未覆盖的必备能力模块自动检索 GitHub 候选仓。")
        step += 1
    if missions.get("total_missions", 0) > 0:
        print(f"  {step}. [给便宜模型 Flash] 读取固定动态入口 prompts/runtime/worker_next_run.md，按批次消费派单队列。")
        step += 1
    if not discovered:
        print(f"  {step}. [扩冷门池] 运行 python3 scripts/harvest_builders.py --discover-gems，从 S/A 级人物近期动态挖掘冷门潜力仓。")
        step += 1
    if need_verdict > 0:
        print(f"  {step}. [回 Codex 维护/收口] 读取固定动态入口 prompts/runtime/brain_next_run.md，审校卡片、提纯知识、淘汰旧仓并产出 FDE 方案。")
        step += 1
    print("=" * 68)


def main():
    parser = argparse.ArgumentParser(description="GitHub Trend Radar — 想法锚点匹配与大脑-工蜂派单引擎")
    parser.add_argument("--init-ideas", action="store_true", help="初始化私有想法索引 db/ideas/ideas_index.json")
    parser.add_argument("--validate-ideas", action="store_true", help="校验 ideas_index.json 与想法卡规范")
    parser.add_argument("--strict", action="store_true", help="严格模式（校验时缺少想法卡文件视为 FAIL）")
    parser.add_argument("--match", action="store_true", help="0 Token 本地匹配想法与已入库仓，输出 memory/idea_matches.json")
    parser.add_argument("--search-gaps", action="store_true", help="对未覆盖的必备/重要能力模块调 GitHub Search API 搜候选仓")
    parser.add_argument("--max-queries", type=int, default=10, help="--search-gaps 单次最大 GitHub 搜索次数（默认 10）")
    parser.add_argument("--build-missions", action="store_true", help="生成统一优先级派单队列 memory/worker_missions.json")
    parser.add_argument("--status", action="store_true", help="打印三层协同全景状态与下一步建议")
    args = parser.parse_args()

    if not any([
        args.init_ideas,
        args.validate_ideas,
        args.match,
        args.search_gaps,
        args.build_missions,
        args.status,
    ]):
        parser.print_help()
        return

    if args.init_ideas:
        init_ideas_index()
    if args.validate_ideas:
        if not validate_ideas(strict=args.strict):
            sys.exit(1)
    if args.search_gaps:
        rc = run_search_gaps(max_queries=args.max_queries)
        if rc != 0:
            sys.exit(rc)
    elif args.match:
        run_match()
    if args.build_missions:
        build_worker_missions()
    if args.status:
        print_status()


if __name__ == "__main__":
    main()
