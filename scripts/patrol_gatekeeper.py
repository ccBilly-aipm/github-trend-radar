#!/usr/bin/env python3
"""
GitHub Trend Radar — 零依赖采集、评分、重读闸门、信号同步与硬门禁校验脚本
仅使用 Python 3 标准库（兼容 macOS Python 3.9+），支持：
  1. --patrol          : 拉取种子仓与人物元信息（支持 GITHUB_TOKEN / .env / gh CLI 与 ETag 缓存），算分并输出 pending_tasks.json
  2. --sync-signals    : 将 repos_index.json 中关联人物的标签同步回写至 builders_index.json 的 recent_signals_30d
  3. --validate        : 硬门禁校验（Schema、标准标签、分数算术一致、卡片完整性、跨仓重复 Issue 号预警）
  4. --build-dashboard : 将 db/*.json 与 run_log.jsonl 打包为 dashboard/data.js 供本地浏览器直接打开
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from github_api import (
    GitHubAccessError,
    atomic_save_json,
    atomic_write_text,
    github_get_json,
    github_token_for_run,
    load_active_tombstones,
    prune_etag_cache,
)
from insights_parser import (
    collect_valid_distill_anchors,
    load_private_decisions,
    load_public_insights,
)

ROOT = Path(__file__).resolve().parent.parent
DB_DIR = ROOT / "db"
MEMORY_DIR = ROOT / "memory"
DASHBOARD_DIR = ROOT / "dashboard"

EXACT_BOT_LOGINS = {
    "actions-user",
    "github-actions",
    "dependabot",
    "renovate",
    "cla-assistant",
    "mergify",
    "codecov",
    "snyk-bot",
    "pre-commit-ci",
    "claude",
    "codex-bot",
    "copilot",
    "web-flow",
}
BOT_SUBSTRING_PATTERNS = ("[bot]", "-bot", "_bot", "github-actions", "dependabot", "renovate")
DOC_EXTENSIONS = (".md", ".mdx", ".txt", ".rst", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp")
VALID_STATUSES = {"indexed", "hidden_gem_queue", "skipped", "archived"}
VALID_TOMBSTONE_REASONS = {
    "upstream_archived",
    "low_score_skipped",
    "brain_kill_list",
    "superseded",
    "stale_evicted",
    "capacity_evicted",
    "research_only_demo",
}
VALID_BRANCH_STATUSES = {"proposed", "approved", "auto_eligible", "running", "converged", "pruned"}


def load_json(path: Path, default=None):
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data):
    atomic_save_json(path, data)


def load_jsonl(path: Path, limit: int = 50):
    if not path.exists():
        return []
    lines = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                lines.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return lines[-limit:]


def is_bot(login: str, user_type: str = "") -> bool:
    if not login:
        return True
    low = login.lower().strip()
    if user_type.lower() == "bot":
        return True
    if low in EXACT_BOT_LOGINS:
        return True
    return any(p in low for p in BOT_SUBSTRING_PATTERNS)


def parse_semver(tag: str):
    if not tag:
        return None
    m = re.search(r"v?(\d+)\.(\d+)(?:\.(\d+))?", tag)
    if not m:
        return None
    return tuple(int(x or 0) for x in m.groups())


def is_calver(ver: tuple[int, int, int] | None) -> bool:
    return ver is not None and ver[0] >= 2000


def evaluate_reread_gatekeeper(existing: dict, live: dict, triggers: dict) -> tuple[bool, list[str]]:
    """四选一重读闸门判定，返回 (should_reread, reasons)"""
    reasons = []
    if existing.get("force_deep_read"):
        reasons.append("condition_d:force_deep_read")

    snap = existing.get("snapshot", {})
    old_ver = parse_semver(snap.get("last_tag", ""))
    new_ver = parse_semver(live.get("latest_tag", ""))
    ignore_calver = triggers.get("ignore_calver_major", True)
    if old_ver and new_ver:
        calver_skip = ignore_calver and (is_calver(old_ver) or is_calver(new_ver))
        if not calver_skip and triggers.get("semver_major", True) and new_ver[0] > old_ver[0]:
            reasons.append(f"condition_a:major_bump({snap.get('last_tag')}->{live.get('latest_tag')})")
        elif not calver_skip and triggers.get("v0_to_v1", True) and old_ver[0] == 0 and new_ver[0] >= 1:
            reasons.append(f"condition_a:v0_to_v1({live.get('latest_tag')})")

    last_read_str = snap.get("last_read_at")
    days_since = 999
    if last_read_str:
        try:
            dt = datetime.strptime(last_read_str[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
            days_since = (datetime.now(timezone.utc) - dt).days
        except ValueError:
            days_since = 999

    non_doc_commits = live.get("non_doc_commits_since_last", 0)
    tree_changed = bool(live.get("tree_hash") and snap.get("last_tree_hash") and live.get("tree_hash") != snap.get("last_tree_hash"))
    if (
        days_since >= triggers.get("min_days_since_last_read", 14)
        and non_doc_commits >= triggers.get("min_non_doc_commits", 40)
        and (not triggers.get("require_core_tree_hash_change", True) or tree_changed)
    ):
        reasons.append(f"condition_b:non_semver_rewrite(commits={non_doc_commits},tree_changed={tree_changed})")

    old_stars = snap.get("stars", 0)
    new_stars = live.get("stars", 0)
    star_delta = new_stars - old_stars
    if (
        old_stars > 0
        and new_stars >= old_stars * triggers.get("star_multiplier", 2.0)
        and star_delta >= triggers.get("min_star_delta", 1000)
    ):
        reasons.append(f"condition_c:star_inflection(+{star_delta})")

    if live.get("new_sa_builders_count", 0) >= triggers.get("min_new_sa_builders", 2):
        reasons.append(f"condition_c:new_sa_builders({live.get('new_sa_builders_count')})")

    return (len(reasons) > 0, reasons)


def get_org_floor_weight(full_name: str, scoring_cfg: dict) -> float:
    floors = scoring_cfg.get("org_tier_floors", {})
    if not full_name or "/" not in full_name:
        return 0.0
    org = full_name.split("/", 1)[0].lower()
    if org in {o.lower() for o in floors.get("tier_s_orgs", [])}:
        return float(floors.get("tier_s_floor_weight", 2.5))
    if org in {o.lower() for o in floors.get("tier_a_orgs", [])}:
        return float(floors.get("tier_a_floor_weight", 1.5))
    return 0.0


def compute_repo_score(metrics: dict, scoring_cfg: dict) -> dict:
    """按 db/scoring_model.json (v1.1.0+) 计算多维防刷榜分数"""
    w = scoring_cfg["weights"]
    f = scoring_cfg.get("formulas", {})
    f_code = f.get("code_activity", {})
    f_builder = f.get("builder_endorsement", {})
    f_demand = f.get("demand_density", {})
    f_mom = f.get("star_momentum", {})

    s_code = min(
        100.0,
        metrics.get("active_contributors_30d", 0) * float(f_code.get("contributor_multiplier", 12.0))
        + metrics.get("non_doc_ratio", 0.5) * float(f_code.get("non_doc_ratio_multiplier", 40.0)),
    )

    builder_sum = float(metrics.get("builder_weight_sum", 0.0))
    org_floor = get_org_floor_weight(metrics.get("full_name", ""), scoring_cfg)
    effective_builder_weight = max(builder_sum, org_floor)
    s_builder = min(100.0, effective_builder_weight * float(f_builder.get("score_per_weight_unit", 20.0)))

    if metrics.get("issues_disabled"):
        proxy_events = max(0, metrics.get("proxy_demand_events_30d", 0))
        stars = max(1, metrics.get("stars", 1))
        forks = max(0, metrics.get("forks", 0))
        fork_star_ratio = forks / stars
        s_demand = min(
            100.0,
            math.log2(proxy_events + 1) * float(f_demand.get("issues_disabled_proxy_log_multiplier", 9.0))
            + min(
                float(f_demand.get("issues_disabled_fork_star_cap", 40.0)),
                fork_star_ratio * float(f_demand.get("issues_disabled_fork_star_multiplier", 250.0)),
            ),
        )
    else:
        valid_ip = max(0, metrics.get("valid_issues_prs_30d", 0))
        tf_ratio = max(0.0, float(metrics.get("technical_fork_ratio", 0.0)))
        s_demand = min(
            100.0,
            math.log2(valid_ip + 1) * float(f_demand.get("issue_log_multiplier", 8.5))
            + min(
                float(f_demand.get("tech_fork_ratio_cap", 30.0)),
                tf_ratio * float(f_demand.get("tech_fork_ratio_multiplier", 150.0)),
            ),
        )

    star_14d = max(0, metrics.get("star_delta_14d", 0))
    s_momentum = min(100.0, math.log2(star_14d + 1) * float(f_mom.get("log2_14d_multiplier", 6.5)))

    penalty = 0.0
    p_cfg = scoring_cfg["penalties"]
    name_lower = metrics.get("full_name", "").lower()
    repo_type = metrics.get("repo_type", "code_runtime")
    type_cfg = scoring_cfg.get("repo_types", {}).get(repo_type, {})
    exempt_low_code = bool(type_cfg.get("exempt_low_code_penalty", False))

    if "awesome-" in name_lower or (
        not exempt_low_code
        and metrics.get("code_file_ratio", 1.0) < p_cfg["awesome_or_low_code_ratio"]["code_file_ratio_below"]
    ):
        penalty += p_cfg["awesome_or_low_code_ratio"]["deduct_points"]

    hl = p_cfg["high_star_low_activity"]
    if (
        not metrics.get("issues_disabled")
        and not metrics.get("opendigger_missing")
        and metrics.get("stars", 0) > hl["stars_above"]
        and metrics.get("active_contributors_30d", 0) <= hl["active_code_contributors_30d_max"]
        and metrics.get("valid_issues_prs_30d", 0) <= hl["valid_issues_prs_30d_max"]
    ):
        penalty += hl["deduct_points"]

    raw = (
        w["code_activity"] * s_code
        + w["builder_endorsement"] * s_builder
        + w["demand_density"] * s_demand
        + w["star_momentum"] * s_momentum
        - penalty
    )
    total = round(max(0.0, min(100.0, raw)), 1)

    rt = scoring_cfg.get("routing_thresholds", {})
    hg = rt.get("hidden_gem_queue", {})
    if total >= rt.get("daily_must_read_min_score", 65):
        route = "daily_must_read"
    elif (
        metrics.get("stars", 0) < hg.get("stars_below", 1500)
        and total >= hg.get("min_total_score", 45)
        and (s_builder >= hg.get("min_builder_score_or", 60) or s_code >= hg.get("min_code_score_or", 70))
    ):
        route = "hidden_gem_queue"
    else:
        route = "skipped"

    return {
        "total": total,
        "route": route,
        "effective_builder_weight": round(effective_builder_weight, 2),
        "breakdown": {
            "code": round(s_code, 1),
            "builder": round(s_builder, 1),
            "demand": round(s_demand, 1),
            "momentum": round(s_momentum, 1),
            "penalty": round(penalty, 1),
        },
    }


def fetch_opendigger_metric(path_key: str, metric: str):
    url = f"https://oss.open-digger.cn/github/{path_key}/{metric}.json"
    req = urllib.request.Request(url, headers={"User-Agent": "github-trend-radar/1.1"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            monthly = sorted(
                ((k, v) for k, v in data.items() if re.match(r"^\d{4}-\d{2}$", k) and isinstance(v, (int, float))),
                key=lambda kv: kv[0],
            )
            return monthly
    except Exception:
        return []


def fetch_opendigger_openrank(login: str):
    monthly = fetch_opendigger_metric(login, "openrank")
    if not monthly:
        return None
    recent = [v for _, v in monthly[-12:]]
    return round(sum(recent) / len(recent), 2)


def fetch_latest_tag(full_name: str, token: str | None, etag_cache: dict) -> str:
    try:
        rel_data, _ = github_get_json(f"https://api.github.com/repos/{full_name}/releases/latest", token, etag_cache)
        tag = rel_data.get("tag_name", "")
        if tag:
            return tag
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
    except GitHubAccessError:
        raise
    except Exception:
        pass

    # 兼容仅发布 prerelease 的仓库（如 deepseek-harness）
    try:
        rels, _ = github_get_json(f"https://api.github.com/repos/{full_name}/releases?per_page=1", token, etag_cache)
        if isinstance(rels, list) and rels:
            return rels[0].get("tag_name", "")
    except GitHubAccessError:
        raise
    except Exception:
        pass
    return ""


def fetch_head_and_tree(full_name: str, default_branch: str, token: str | None, etag_cache: dict) -> tuple[str, str]:
    try:
        commit_data, _ = github_get_json(
            f"https://api.github.com/repos/{full_name}/commits/{default_branch}", token, etag_cache
        )
        head_sha = commit_data.get("sha", "")
        tree_sha = ((commit_data.get("commit") or {}).get("tree") or {}).get("sha", "")
        return head_sha, tree_sha[:12]
    except GitHubAccessError:
        raise
    except Exception:
        return "", ""


def estimate_non_doc_commits_since(
    full_name: str, last_sha: str, head_sha: str, token: str | None, etag_cache: dict
) -> int:
    if not last_sha or not head_sha or last_sha == head_sha:
        return 0
    try:
        cmp_data, _ = github_get_json(
            f"https://api.github.com/repos/{full_name}/compare/{last_sha}...{head_sha}", token, etag_cache
        )
        commits = cmp_data.get("commits", [])
        files = cmp_data.get("files", [])
        non_bot_commits = 0
        for c in commits:
            author = c.get("author") or {}
            login = author.get("login", "")
            user_type = author.get("type", "")
            if login and is_bot(login, user_type):
                continue
            non_bot_commits += 1
        # 如果 diff 文件全为文档，则归零
        if files and all((f.get("filename", "").lower().endswith(DOC_EXTENSIONS)) for f in files):
            return 0
        # compare 接口 commits 最多返回 250 条，若 ahead_by 更大则按非 Bot 比例外推
        ahead = int(cmp_data.get("ahead_by", non_bot_commits))
        if commits and ahead > len(commits):
            ratio = non_bot_commits / len(commits)
            return int(round(ahead * ratio))
        return non_bot_commits
    except GitHubAccessError:
        raise
    except Exception:
        return 0


def fetch_github_activity_fallback(
    full_name: str, token: str | None, etag_cache: dict
) -> tuple[int, int]:
    """当 OpenDigger 暂无该仓月度数据时，回退到 GitHub API 估算近 30 天活跃贡献者与需求事件数"""
    since_iso = (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    active_authors: set[str] = set()
    recent_issues = 0
    try:
        commits, _ = github_get_json(
            f"https://api.github.com/repos/{full_name}/commits?since={since_iso}&per_page=100",
            token,
            etag_cache,
        )
        for c in commits or []:
            author = c.get("author") or {}
            login = author.get("login", "")
            user_type = author.get("type", "")
            if login and not is_bot(login, user_type):
                active_authors.add(login)
    except GitHubAccessError:
        raise
    except Exception:
        pass

    try:
        issues, _ = github_get_json(
            f"https://api.github.com/repos/{full_name}/issues?state=all&since={since_iso}&per_page=100",
            token,
            etag_cache,
        )
        for it in issues or []:
            user = it.get("user") or {}
            if not is_bot(user.get("login", ""), user.get("type", "")):
                recent_issues += 1
    except GitHubAccessError:
        raise
    except Exception:
        pass

    return len(active_authors), recent_issues


def find_associated_sa_builders(full_name: str, builders_idx: dict) -> tuple[list[str], float]:
    matched = []
    weight_sum = 0.0
    target = full_name.lower()
    for login, b in builders_idx.get("items", {}).items():
        core = {r.lower() for r in b.get("core_repos", [])}
        sig_repos = {(s.get("repo") or "").lower() for s in b.get("recent_signals_30d", [])}
        if target in core or target in sig_repos:
            matched.append(login)
            weight_sum += float(b.get("weight_multiplier", 0.0))
    return sorted(matched), round(weight_sum, 2)


def run_patrol() -> int:
    token = github_token_for_run()

    model_cfg = load_json(DB_DIR / "scoring_model.json")
    seeds = load_json(DB_DIR / "seeds.json")
    repos_idx = load_json(DB_DIR / "repos_index.json")
    builders_idx = load_json(DB_DIR / "builders_index.json")
    etag_cache = load_json(MEMORY_DIR / "etag_cache.json", default={})

    active_tombstones = load_active_tombstones(DB_DIR)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    pending_tasks = []
    skipped = []
    errors = []
    blocked = None
    checked_ok = 0

    # v2.0 全库巡检：合并 seeds.json 标杆仓 + db/repos_index.json 中所有活跃非种子仓，同时跳过已立碑仓
    patrol_targets: list[dict] = []
    seen_targets: set[str] = set()
    for seed in seeds.get("seed_repos", []):
        fn = seed.get("full_name", "")
        if not fn or fn.lower() in active_tombstones or fn.lower() in seen_targets:
            continue
        seen_targets.add(fn.lower())
        patrol_targets.append(seed)

    for fn, item in repos_idx.get("items", {}).items():
        if fn.lower() in seen_targets or fn.lower() in active_tombstones:
            continue
        if item.get("status") not in ("indexed", "hidden_gem_queue"):
            continue
        seen_targets.add(fn.lower())
        patrol_targets.append({
            "full_name": fn,
            "repo_type": item.get("repo_type", "code_runtime"),
            "focus": item.get("one_liner", ""),
            "category": "indexed_non_seed",
        })

    for seed in patrol_targets:
        full_name = seed["full_name"]
        try:
            repo_data, _ = github_get_json(f"https://api.github.com/repos/{full_name}", token, etag_cache)
            rel_tag = fetch_latest_tag(full_name, token, etag_cache)
            default_branch = repo_data.get("default_branch", "main")
            head_sha, tree_hash = fetch_head_and_tree(full_name, default_branch, token, etag_cache)

            stars = int(repo_data.get("stargazers_count", 0))
            forks = int(repo_data.get("forks_count", 0))
            has_issues = bool(repo_data.get("has_issues", True))
            is_archived = bool(repo_data.get("archived", False))

            matched_builders, builder_w_sum = find_associated_sa_builders(full_name, builders_idx)
            existing = repos_idx["items"].get(full_name)

            if existing:
                if is_archived:
                    flags = list(existing.get("data_flags") or [])
                    if "upstream_archived" not in flags:
                        flags.append("upstream_archived")
                        existing["data_flags"] = flags
                    existing["status"] = "archived"
                    existing["snapshot"]["stars"] = stars
                    existing["snapshot"]["last_checked_at"] = today
                    skipped.append(full_name)
                    checked_ok += 1
                    continue
                old_builders = set(existing.get("associated_builders", []))
                new_sa = [
                    login for login in matched_builders
                    if login not in old_builders
                    and (builders_idx.get("items", {}).get(login, {}).get("tier") in ("S", "A"))
                ]
                non_doc_commits = estimate_non_doc_commits_since(
                    full_name,
                    existing.get("snapshot", {}).get("last_sha", ""),
                    head_sha,
                    token,
                    etag_cache,
                )
                should_read, reasons = evaluate_reread_gatekeeper(
                    existing,
                    {
                        "stars": stars,
                        "latest_tag": rel_tag,
                        "tree_hash": tree_hash,
                        "non_doc_commits_since_last": non_doc_commits,
                        "new_sa_builders_count": len(new_sa),
                    },
                    model_cfg["reread_triggers"],
                )
                existing["snapshot"]["stars"] = stars
                existing["snapshot"]["last_checked_at"] = today
                if should_read:
                    pending_tasks.append({
                        "full_name": full_name,
                        "action": "reread",
                        "reasons": reasons,
                        "stars": stars,
                        "forks": forks,
                        "has_issues": has_issues,
                        "latest_tag": rel_tag,
                        "head_sha": head_sha,
                        "tree_hash": tree_hash,
                        "non_doc_commits_since_last": non_doc_commits,
                        "associated_builders": matched_builders,
                    })
                else:
                    skipped.append(full_name)
            else:
                # OpenDigger 数据集以仓库规范大小写建目录（如 Tencent/WeKnora），
                # 直接使用用户输入的小写 full_name 会 404 并误判为指标缺失。
                canonical_name = repo_data.get("full_name") or full_name
                od_stars = fetch_opendigger_metric(canonical_name, "stars")
                od_issues = fetch_opendigger_metric(canonical_name, "issues_new")
                od_tfork = fetch_opendigger_metric(canonical_name, "technical_fork")
                od_part = fetch_opendigger_metric(canonical_name, "participants")
                opendigger_missing = not (od_stars or od_issues or od_part)
                if opendigger_missing and canonical_name != full_name:
                    od_stars = fetch_opendigger_metric(full_name, "stars")
                    od_issues = fetch_opendigger_metric(full_name, "issues_new")
                    od_tfork = fetch_opendigger_metric(full_name, "technical_fork")
                    od_part = fetch_opendigger_metric(full_name, "participants")
                    opendigger_missing = not (od_stars or od_issues or od_part)

                star_14d = int(round((od_stars[-1][1] if od_stars else 0) * (14.0 / 30.0)))
                issues_30d = int(od_issues[-1][1]) if od_issues else 0
                tfork_30d = int(od_tfork[-1][1]) if od_tfork else 0
                active_contrib = int(od_part[-1][1]) if od_part else 0

                if opendigger_missing:
                    fb_contrib, fb_issues = fetch_github_activity_fallback(full_name, token, etag_cache)
                    active_contrib = max(active_contrib, fb_contrib)
                    issues_30d = max(issues_30d, fb_issues)

                metrics = {
                    "full_name": full_name,
                    "stars": stars,
                    "forks": forks,
                    "issues_disabled": not has_issues,
                    "opendigger_missing": opendigger_missing,
                    "active_contributors_30d": active_contrib,
                    "non_doc_ratio": 0.7,
                    "builder_weight_sum": builder_w_sum,
                    "valid_issues_prs_30d": issues_30d,
                    "technical_fork_ratio": (tfork_30d / max(1, forks)) if forks else 0.0,
                    "proxy_demand_events_30d": tfork_30d if tfork_30d > 0 else issues_30d,
                    "star_delta_14d": star_14d,
                    "repo_type": seed.get("repo_type", "code_runtime"),
                }
                est = compute_repo_score(metrics, model_cfg["repo_scoring"])
                pending_tasks.append({
                    "full_name": full_name,
                    "action": "initial_read",
                    "reasons": ["new_seed_repo"],
                    "stars": stars,
                    "forks": forks,
                    "has_issues": has_issues,
                    "opendigger_missing": opendigger_missing,
                    "latest_tag": rel_tag,
                    "head_sha": head_sha,
                    "tree_hash": tree_hash,
                    "associated_builders": matched_builders,
                    "estimated_score": est,
                    "focus": seed.get("focus", ""),
                    "category": seed.get("category", ""),
                })
            checked_ok += 1
        except GitHubAccessError as exc:
            blocked = exc
            msg = f"{full_name}: {exc}"
            errors.append(msg)
            print(f"[ERROR] {msg}")
            break
        except urllib.error.HTTPError as exc:
            msg = f"{full_name}: HTTP {exc.code} {exc.reason}"
            errors.append(msg)
            print(f"[ERROR] 抓取 {msg}")
        except Exception as exc:
            msg = f"{full_name}: {exc}"
            errors.append(msg)
            print(f"[ERROR] 抓取 {msg}")

    if blocked is None:
        # 尝试刷新人物 OpenRank
        for login, b_item in builders_idx.get("items", {}).items():
            or_val = fetch_opendigger_openrank(login)
            if or_val is not None:
                b_item["openrank_12m_avg"] = or_val
            b_item["last_checked_at"] = today
        builders_idx["updated_at"] = today
        save_json(DB_DIR / "builders_index.json", builders_idx)

    patrol_status = "ok"
    if blocked:
        patrol_status = blocked.status
    elif checked_ok == 0 and errors:
        patrol_status = "failed"
    elif errors:
        patrol_status = "partial_degraded"

    if checked_ok > 0:
        repos_idx["updated_at"] = today
        save_json(DB_DIR / "repos_index.json", repos_idx)

    etag_cache, _ = prune_etag_cache(etag_cache)
    save_json(MEMORY_DIR / "etag_cache.json", etag_cache)
    save_json(MEMORY_DIR / "pending_tasks.json", {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": patrol_status,
        "checked_ok": checked_ok,
        "error_count": len(errors),
        "rate_limited_count": int(patrol_status == "degraded_rate_limited"),
        "pending_count": len(pending_tasks),
        "skipped_count": len(skipped),
        "tasks": pending_tasks,
        "skipped": skipped,
        "errors": errors,
    })

    if patrol_status in ("degraded_rate_limited", "failed"):
        print(f"[ERROR] 巡检未完成（status={patrol_status}，成功 {checked_ok} / 失败 {len(errors)}）。")
        return 2

    print(f"[OK] 巡检完成（status={patrol_status}）：成功 {checked_ok}，待深读 {len(pending_tasks)}，闸门跳过 {len(skipped)}，失败 {len(errors)}。")
    return 0


def sync_builder_signals() -> int:
    """双向同步：
    1) 将 builders_index.json 中已归属 core_repos 的人物回填至已入库仓的 associated_builders（防止扩库后误触重读）；
    2) 将 repos_index.json 中已入库仓的标签同步回写至 builders_index.json 的 recent_signals_30d（用于趋势簇聚类）。
    """
    model_cfg = load_json(DB_DIR / "scoring_model.json", default={})
    repos_idx = load_json(DB_DIR / "repos_index.json", default={"items": {}})
    builders_idx = load_json(DB_DIR / "builders_index.json", default={"items": {}})

    window_days = int(model_cfg.get("builder_weighting", {}).get("trend_cluster", {}).get("window_days", 30))
    now_utc = datetime.now(timezone.utc)
    cutoff_str = (now_utc - timedelta(days=window_days)).strftime("%Y-%m-%d")
    today = now_utc.strftime("%Y-%m-%d")

    backfilled = 0
    for full_name, item in repos_idx.get("items", {}).items():
        if item.get("status") not in ("indexed", "hidden_gem_queue"):
            continue
        matched_logins, _ = find_associated_sa_builders(full_name, builders_idx)
        merged = sorted(set(item.get("associated_builders", [])) | set(matched_logins))
        if merged != item.get("associated_builders", []):
            item["associated_builders"] = merged
            backfilled += 1

    if backfilled > 0:
        repos_idx["updated_at"] = today
        save_json(DB_DIR / "repos_index.json", repos_idx)

    synced = 0
    for full_name, item in repos_idx.get("items", {}).items():
        if item.get("status") not in ("indexed", "hidden_gem_queue"):
            continue
        tags = item.get("tags", [])
        observed = (item.get("snapshot") or {}).get("last_read_at") or today
        if observed < cutoff_str:
            continue
        for login in item.get("associated_builders", []):
            b = builders_idx.get("items", {}).get(login)
            if not b:
                continue
            signals = [
                s for s in b.get("recent_signals_30d", [])
                if (s.get("observed_at") or "0000-00-00") >= cutoff_str and s.get("repo") != full_name
            ]
            event_type = "core_repo" if full_name in b.get("core_repos", []) else "active_commit"
            signals.append({
                "repo": full_name,
                "event_type": event_type,
                "tags": tags,
                "observed_at": observed,
            })
            b["recent_signals_30d"] = signals
            synced += 1

    builders_idx["updated_at"] = today
    save_json(DB_DIR / "builders_index.json", builders_idx)
    print(f"[OK] 人物信号双向同步完成：回填 {backfilled} 个仓库的关联人物，更新 {synced} 条近 {window_days} 天信号。")
    return synced


def associated_builder_weight_sum(full_name: str, item: dict, builders_idx: dict) -> float:
    """按照最新回填的 associated_builders 与人物库，汇总该仓的有效人物权重和。"""
    names = set(item.get("associated_builders") or [])
    matched, _ = find_associated_sa_builders(full_name, builders_idx)
    names.update(matched)
    items = builders_idx.get("items", {})
    return round(sum(float(items[name].get("weight_multiplier", 0.0)) for name in names if name in items), 2)


def recalibrate_scores(dry_run: bool = False, repos_filter: set[str] | None = None) -> int:
    """按最新人物权重与组织保底重算已入库仓的 builder 分和加权总分（保留其余实测维度）。"""
    scoring_model = load_json(DB_DIR / "scoring_model.json")
    if not scoring_model:
        print("[FAIL] 缺少 db/scoring_model.json，无法执行口径校准。")
        return 2
    repos_idx = load_json(DB_DIR / "repos_index.json", default={"items": {}})
    builders_idx = load_json(DB_DIR / "builders_index.json", default={"items": {}})

    cfg = scoring_model["repo_scoring"]
    weights = cfg["weights"]
    per_unit = float(cfg.get("formulas", {}).get("builder_endorsement", {}).get("score_per_weight_unit", 20.0))
    filters = {name.strip().lower() for name in (repos_filter or set()) if name.strip()}

    rows = []
    changed = []
    for full_name, item in (repos_idx.get("items") or {}).items():
        if filters and full_name.lower() not in filters:
            continue
        breakdown = item.get("score_breakdown") or {}
        if not all(key in breakdown for key in ("code", "builder", "demand", "momentum", "penalty")):
            print(f"[WARN] {full_name} 缺少完整 score_breakdown，跳过口径校准。")
            continue

        builder_sum = associated_builder_weight_sum(full_name, item, builders_idx)
        org_floor = get_org_floor_weight(full_name, cfg)
        effective_weight = max(builder_sum, org_floor)
        new_builder = round(min(100.0, effective_weight * per_unit), 1)
        raw = (
            weights["code_activity"] * float(breakdown["code"])
            + weights["builder_endorsement"] * new_builder
            + weights["demand_density"] * float(breakdown["demand"])
            + weights["star_momentum"] * float(breakdown["momentum"])
            - float(breakdown["penalty"])
        )
        new_total = round(max(0.0, min(100.0, raw)), 1)
        old_total = float(item.get("repo_score") or 0.0)
        old_builder = float(breakdown.get("builder") or 0.0)
        rows.append({
            "full_name": full_name,
            "status": item.get("status", ""),
            "old_total": old_total,
            "new_total": new_total,
            "old_builder": old_builder,
            "new_builder": new_builder,
            "builder_sum": builder_sum,
            "org_floor": org_floor,
        })
        if abs(new_total - old_total) > 0.05 or abs(new_builder - old_builder) > 0.05:
            changed.append((full_name, item, new_total, new_builder))

    mode = "dry-run 预演" if dry_run else "写回"
    print(f"[校准] 口径校准{mode}：扫描 {len(rows)} 仓，需变更 {len(changed)} 仓。")
    if rows:
        print(f"{'仓库':36} {'状态':16} {'原分':>6} {'新分':>6} {'原builder':>9} {'新builder':>9} {'权重和':>6} {'保底':>4}")
        for row in rows:
            print(
                f"{row['full_name']:36} {row['status']:16} {row['old_total']:>6.1f} {row['new_total']:>6.1f}"
                f" {row['old_builder']:>9.1f} {row['new_builder']:>9.1f} {row['builder_sum']:>6.2f} {row['org_floor']:>4.1f}"
            )

    if dry_run:
        print(f"[OK] dry-run 完成：{len(changed)} 仓将在正式执行时更新 repos_index.json 与卡片头部 RepoScore。")
        return 0

    if not changed:
        print("[OK] 所有仓库口径已一致，无需写回。")
        return 0

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for full_name, item, new_total, new_builder in changed:
        item.setdefault("score_breakdown", {})["builder"] = new_builder
        item["repo_score"] = new_total

        card_rel = item.get("card_path") or ""
        if not card_rel:
            continue
        card_path = ROOT / card_rel
        if not card_path.exists():
            continue
        card_text = card_path.read_text(encoding="utf-8")
        new_text, replaced = re.subn(
            r"(RepoScore\s*\|\s*\*\*)[0-9.]+(\*\*)",
            lambda m: f"{m.group(1)}{new_total}{m.group(2)}",
            card_text,
            count=1,
        )
        if replaced:
            atomic_write_text(card_path, new_text)

    repos_idx["updated_at"] = today
    save_json(DB_DIR / "repos_index.json", repos_idx)
    print(f"[OK] 已写回 {len(changed)} 仓的 builder 分与 repo_score，并同步对应卡片头部 RepoScore。")
    return 0


def validate_db(strict: bool = False) -> bool:
    required_files = [
        DB_DIR / "scoring_model.json",
        DB_DIR / "seeds.json",
        DB_DIR / "taxonomy.json",
        DB_DIR / "repos_index.json",
        DB_DIR / "builders_index.json",
    ]
    ok = True
    warnings = 0

    for p in required_files:
        if not p.exists():
            print(f"[FAIL] 缺少必要文件: {p}")
            ok = False
            continue
        try:
            load_json(p)
        except json.JSONDecodeError as e:
            print(f"[FAIL] JSON 格式错误 {p}: {e}")
            ok = False

    if not ok:
        return False

    scoring_model = load_json(DB_DIR / "scoring_model.json")
    taxonomy = load_json(DB_DIR / "taxonomy.json")
    repos_idx = load_json(DB_DIR / "repos_index.json")
    builders_idx = load_json(DB_DIR / "builders_index.json")

    weights = scoring_model["repo_scoring"]["weights"]
    valid_repo_types = set(scoring_model["repo_scoring"].get("repo_types", {}).keys()) | {"code_runtime"}
    aliases = taxonomy.get("aliases", {})

    canonical = set()
    for d in taxonomy.get("domains", {}).values():
        canonical.update(d.get("canonical_tags", []))

    required_item_fields = [
        "full_name", "url", "status", "repo_score", "score_breakdown",
        "tags", "one_liner", "card_path", "snapshot",
    ]
    required_card_sections = ["## 1.", "## 2.", "## 3.", "## 4.", "## 5."]

    issue_occurrences: dict[str, list[str]] = {}

    for name, item in repos_idx.get("items", {}).items():
        # 1. 必填字段校验
        missing = [k for k in required_item_fields if k not in item]
        if missing:
            print(f"[FAIL] {name} 缺少必填字段: {missing}")
            ok = False

        status = item.get("status")
        if status not in VALID_STATUSES:
            print(f"[FAIL] {name} 的 status='{status}' 非法（允许值: {sorted(VALID_STATUSES)}）")
            ok = False

        rtype = item.get("repo_type")
        if rtype and rtype not in valid_repo_types:
            print(f"[FAIL] {name} 的 repo_type='{rtype}' 不在 scoring_model.json 定义中")
            ok = False

        # 2. 标签硬门禁
        tags = item.get("tags", [])
        bad_tags = [t for t in tags if t not in canonical]
        if bad_tags:
            hints = [f"{t}->{aliases[t]}" for t in bad_tags if t in aliases]
            hint_str = f"（建议归并: {', '.join(hints)}）" if hints else ""
            print(f"[FAIL] {name} 包含非标准标签 {bad_tags}{hint_str}")
            ok = False
        if status in ("indexed", "hidden_gem_queue") and not (2 <= len(tags) <= 4):
            print(f"[FAIL] {name} 标签数量为 {len(tags)}，要求严格为 2~4 个")
            ok = False

        # 3. 评分算术一致性硬门禁
        bd = item.get("score_breakdown") or {}
        if all(k in bd for k in ("code", "builder", "demand", "momentum", "penalty")):
            raw = (
                weights["code_activity"] * float(bd["code"])
                + weights["builder_endorsement"] * float(bd["builder"])
                + weights["demand_density"] * float(bd["demand"])
                + weights["star_momentum"] * float(bd["momentum"])
                - float(bd["penalty"])
            )
            expected = round(max(0.0, min(100.0, raw)), 1)
            actual = float(item.get("repo_score", -1))
            if abs(expected - actual) > 0.2:
                print(f"[FAIL] {name} 分数算术不一致：repo_score={actual}，按 breakdown 应为 {expected}")
                ok = False
        else:
            print(f"[FAIL] {name} 的 score_breakdown 缺少必要维度")
            ok = False

        # 4. 摘要卡存在性与结构完整性硬门禁
        card_rel = item.get("card_path", "")
        if status == "indexed":
            card_path = ROOT / card_rel
            if not card_rel or not card_path.exists():
                print(f"[FAIL] {name} 缺少摘要卡文件: {card_rel}")
                ok = False
            else:
                card_text = card_path.read_text(encoding="utf-8")
                missing_sec = [sec for sec in required_card_sections if sec not in card_text]
                if missing_sec:
                    print(f"[FAIL] {name} 摘要卡缺少必要章节: {missing_sec}")
                    ok = False

                # 校验卡片头部 RepoScore 与 JSON 同步
                m_score = re.search(r"RepoScore\s*\|\s*\*\*([0-9.]+)\*\*", card_text)
                if m_score:
                    md_score = float(m_score.group(1))
                    if abs(md_score - float(item.get("repo_score", -1))) > 0.2:
                        print(f"[FAIL] {name} 卡片头部 RepoScore({md_score}) 与 repos_index.json({item.get('repo_score')}) 不一致")
                        ok = False

                # 收集卡片内引用的 Issue/PR 编号，用于跨仓串扰检测
                for issue_num in set(re.findall(r"(?<!\w)#(\d{3,6})(?!\w)", card_text)):
                    issue_occurrences.setdefault(issue_num, []).append(name)

        # 5. 检查关联人物信号是否已同步到 builders_index.json（仅针对 indexed / hidden_gem_queue 活跃仓）
        if status in ("indexed", "hidden_gem_queue"):
            for login in item.get("associated_builders", []):
                b = builders_idx.get("items", {}).get(login)
                if not b:
                    print(f"[WARN] {name} 关联人物 @{login} 未在 builders_index.json 中建档")
                    warnings += 1
                    continue
                sig_repos = {s.get("repo") for s in b.get("recent_signals_30d", [])}
                if name not in sig_repos:
                    print(f"[WARN] @{login} 的 recent_signals_30d 尚未同步 {name}（请运行 --sync-signals）")
                    warnings += 1

    # 6. 跨仓重复 Issue 编号串扰预警（如 Flash 连读多仓时把 A 仓 Issue 写进 B 仓）
    for issue_num, repos_list in sorted(issue_occurrences.items()):
        if len(repos_list) > 1:
            level = "FAIL" if strict else "WARN"
            print(f"[{level}] 检测到疑似跨仓 Issue 串扰：#{issue_num} 同时出现在 {repos_list}，请人工核对真实归属！")
            warnings += 1
            if strict:
                ok = False

    # 7. v2.0 资产门禁：生命周期策略、墓碑、提纯锚点与研究前沿状态机
    policy = {}
    policy_path = DB_DIR / "lifecycle_policy.json"
    if not policy_path.exists():
        print(f"[FAIL] 缺少 v2.0 生命周期策略文件: {policy_path}")
        ok = False
    else:
        try:
            policy = load_json(policy_path) or {}
        except json.JSONDecodeError as e:
            print(f"[FAIL] JSON 格式错误 {policy_path}: {e}")
            ok = False
        else:
            missing_sections = [
                section
                for section in ("capacity_caps", "retention_scoring", "prompt_evolution", "circuit_breakers")
                if not isinstance(policy.get(section), dict)
            ]
            if missing_sections:
                print(f"[FAIL] db/lifecycle_policy.json 缺少必要配置段: {missing_sections}")
                ok = False

    tomb_path = DB_DIR / "tombstones.json"
    if tomb_path.exists():
        try:
            tombstones = load_json(tomb_path) or {}
        except json.JSONDecodeError as e:
            print(f"[FAIL] JSON 格式错误 {tomb_path}: {e}")
            ok = False
        else:
            tomb_items = tombstones.get("items") if isinstance(tombstones, dict) else None
            if not isinstance(tomb_items, dict):
                print("[FAIL] db/tombstones.json 的 items 必须为 dict")
                ok = False
            else:
                valid_anchors = None
                for name, entry in tomb_items.items():
                    if not isinstance(entry, dict):
                        print(f"[FAIL] 墓碑 {name} 不是有效对象")
                        ok = False
                        continue
                    reason = entry.get("reason")
                    if reason not in VALID_TOMBSTONE_REASONS:
                        print(f"[FAIL] 墓碑 {name} 的 reason='{reason}' 非法（允许值: {sorted(VALID_TOMBSTONE_REASONS)}）")
                        ok = False
                    cooldown = str(entry.get("cooldown_until") or "")
                    try:
                        datetime.strptime(cooldown, "%Y-%m-%d")
                    except ValueError:
                        print(f"[FAIL] 墓碑 {name} 的 cooldown_until='{cooldown}' 不是合法 YYYY-MM-DD")
                        ok = False
                    if not str(entry.get("summary_one_line") or "").strip():
                        print(f"[FAIL] 墓碑 {name} 缺少非空 summary_one_line")
                        ok = False
                    distilled = entry.get("distilled_to") or []
                    if not isinstance(distilled, list):
                        print(f"[FAIL] 墓碑 {name} 的 distilled_to 必须为列表")
                        ok = False
                        distilled = []
                    has_distill = any(str(anchor).strip() for anchor in distilled)
                    if not has_distill and entry.get("no_distillable_value") is not True:
                        print(f"[FAIL] 墓碑 {name} 既未填 distilled_to，也未显式签署 no_distillable_value=true")
                        ok = False
                    for anchor in distilled:
                        anchor_text = str(anchor).strip()
                        if not any(f"#{prefix}" in anchor_text for prefix in ("PAT-", "ANTI-", "SHIFT-", "DEC-")):
                            continue
                        if anchor_text.startswith("private/") and not (ROOT / "private" / "decisions_ledger.md").is_file():
                            print(f"[INFO] 墓碑 {name} 的本地决策锚点跳过校验（未提供私有决策账本）")
                            continue
                        if valid_anchors is None:
                            valid_anchors = collect_valid_distill_anchors(ROOT)
                        if anchor_text not in valid_anchors:
                            level = "FAIL" if strict else "WARN"
                            print(f"[{level}] 墓碑 {name} 的 distilled_to 锚点不存在: {anchor_text}")
                            warnings += 1
                            if strict:
                                ok = False

    frontier_path = MEMORY_DIR / "research_frontier.json"
    if frontier_path.exists():
        try:
            frontier = load_json(frontier_path) or {}
        except json.JSONDecodeError as e:
            print(f"[FAIL] JSON 格式错误 {frontier_path}: {e}")
            ok = False
        else:
            max_depth = int((policy.get("prompt_evolution") or {}).get("max_extension_depth", 2))
            branches = frontier.get("extension_branches") or []
            if not isinstance(branches, list):
                print("[FAIL] memory/research_frontier.json 的 extension_branches 必须为列表")
                ok = False
                branches = []
            for index, branch in enumerate(branches, 1):
                if not isinstance(branch, dict):
                    print(f"[FAIL] 延伸分支 #{index} 不是有效对象")
                    ok = False
                    continue
                branch_id = branch.get("branch_id") or f"#{index}"
                if branch.get("status") not in VALID_BRANCH_STATUSES:
                    print(f"[FAIL] 延伸分支 {branch_id} 的 status='{branch.get('status')}' 非法")
                    ok = False
                try:
                    depth = int(branch.get("depth", 1))
                except (TypeError, ValueError):
                    depth = -1
                if depth < 0 or depth > max_depth:
                    print(f"[FAIL] 延伸分支 {branch_id} 的 depth={branch.get('depth')} 超出上限 {max_depth}")
                    ok = False
                try:
                    budget = int(branch.get("budget_repos", 0))
                except (TypeError, ValueError):
                    budget = -1
                if budget < 0:
                    print(f"[FAIL] 延伸分支 {branch_id} 的 budget_repos={branch.get('budget_repos')} 必须 >= 0")
                    ok = False

    if not ok:
        print(f"[FAIL] 硬门禁校验未通过（warnings={warnings}），请修复上述 [FAIL] 项后再提交或刷新看板。")
        return False

    print(f"[OK] 硬门禁校验通过：{len(repos_idx.get('items', {}))} 个已索引项目，标准标签库 {len(canonical)} 个，warnings={warnings}。")
    return True


def build_dashboard_data():
    seeds = load_json(DB_DIR / "seeds.json", default={})
    repos_idx = load_json(DB_DIR / "repos_index.json", default={"items": {}})
    builders_idx = load_json(DB_DIR / "builders_index.json", default={"items": {}})
    taxonomy = load_json(DB_DIR / "taxonomy.json", default={})
    scoring_model = load_json(DB_DIR / "scoring_model.json", default={})
    pending = load_json(MEMORY_DIR / "pending_tasks.json", default={"tasks": []})
    run_logs = load_jsonl(MEMORY_DIR / "run_log.jsonl", limit=30)

    window_days = int(scoring_model.get("builder_weighting", {}).get("trend_cluster", {}).get("window_days", 30))
    cutoff_str = (datetime.now(timezone.utc) - timedelta(days=window_days)).strftime("%Y-%m-%d")

    tag_builders: dict[str, dict[str, float]] = {}
    for login, b in builders_idx.get("items", {}).items():
        mult = float(b.get("weight_multiplier", 1.0))
        for sig in b.get("recent_signals_30d", []):
            if (sig.get("observed_at") or "9999-99-99") < cutoff_str:
                continue
            for t in sig.get("tags", []):
                tag_builders.setdefault(t, {})[login] = mult

    threshold = scoring_model.get("builder_weighting", {}).get("trend_cluster", {}).get("min_unique_builder_weight_sum", 6.0)
    trend_clusters = []
    for tag, bmap in tag_builders.items():
        w_sum = round(sum(bmap.values()), 1)
        if w_sum >= threshold:
            trend_clusters.append({
                "tag": tag,
                "weight_sum": w_sum,
                "builders": sorted(bmap.keys()),
            })
    trend_clusters.sort(key=lambda x: x["weight_sum"], reverse=True)

    tombstones = load_json(DB_DIR / "tombstones.json", default={"updated_at": "", "items": {}})
    public_tombstones = {
        **tombstones,
        "items": {
            name: {
                **entry,
                "distilled_to": [
                    anchor for anchor in (entry.get("distilled_to") or [])
                    if not str(anchor).strip().startswith(("private/", "db/ideas/"))
                ],
            }
            for name, entry in (tombstones.get("items") or {}).items()
        },
    }
    payload = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "seeds": seeds,
        "repos_index": repos_idx,
        "builders_index": builders_idx,
        "taxonomy": taxonomy,
        "scoring_model": scoring_model,
        "trend_clusters": trend_clusters,
        "run_logs": list(reversed(run_logs)),
        "insights": load_public_insights(DB_DIR),
        "tombstones": public_tombstones,
        "lifecycle_policy_version": load_json(
            DB_DIR / "lifecycle_policy.json", default={"version": "2.0.0"}
        ).get("version", "2.0.0"),
    }

    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DASHBOARD_DIR / "data.js"
    atomic_write_text(out_path, "window.RADAR_DATA = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n")

    # 公私双轨硬隔离：私有想法、匹配报告与派单队列单独写入被 .gitignore 保护的 dashboard/private_data.js
    ideas_idx = load_json(DB_DIR / "ideas" / "ideas_index.json", default={"items": {}, "user_focus_themes": []})
    idea_matches = load_json(MEMORY_DIR / "idea_matches.json", default={"ideas": [], "gap_candidates": []})
    worker_missions = load_json(MEMORY_DIR / "worker_missions.json", default={"missions": [], "counts_by_type": {}})
    discovered = load_json(MEMORY_DIR / "discovered_candidates.json", default={})
    lifecycle_report = load_json(MEMORY_DIR / "lifecycle_report.json", default={})
    research_frontier = load_json(MEMORY_DIR / "research_frontier.json", default={})
    research_frontier.pop("_pending_post_worker", None)

    private_payload = {
        "generated_at": payload["generated_at"],
        "has_user_context": (ROOT / "private" / "user_context.md").exists(),
        "ideas_index": ideas_idx,
        "idea_matches": idea_matches,
        "worker_missions": worker_missions,
        "discovered_candidates": discovered,
        "pending_tasks": pending,
        "lifecycle_report": lifecycle_report,
        "research_frontier": research_frontier,
        "tombstones": tombstones,
        "tombstones_count": len(tombstones.get("items") or {}),
        "decisions_ledger": load_private_decisions(ROOT),
    }
    priv_path = DASHBOARD_DIR / "private_data.js"
    atomic_write_text(
        priv_path, "window.RADAR_PRIVATE_DATA = " + json.dumps(private_payload, ensure_ascii=False, indent=2) + ";\n"
    )

    print(f"[OK] 已生成公开看板数据包: {out_path}")
    print(f"[OK] 已生成私有看板数据包（仅本地，已 .gitignore 隔离）: {priv_path}")


def main():
    parser = argparse.ArgumentParser(description="GitHub Trend Radar 工具脚本")
    parser.add_argument("--patrol", action="store_true", help="执行 GitHub 元数据巡检与重读闸门判定")
    parser.add_argument("--sync-signals", action="store_true", help="同步 repos_index 关联人物标签至 builders_index.recent_signals_30d")
    parser.add_argument("--validate", action="store_true", help="执行硬门禁校验（Schema/标签/算术/卡片/串扰检测）")
    parser.add_argument("--strict", action="store_true", help="与 --validate 配合使用，将跨仓 Issue 串扰视为 FAIL")
    parser.add_argument("--build-dashboard", action="store_true", help="重新生成 dashboard/data.js")
    parser.add_argument("--recalibrate", action="store_true", help="按最新人物权重与组织保底重算已入库仓的 builder 分与 repo_score")
    parser.add_argument("--dry-run", action="store_true", help="配合 --recalibrate 仅打印变更前后对比，不写任何文件")
    parser.add_argument("--repos", type=str, default="", help="配合 --recalibrate 只校准指定仓库（逗号分隔 owner/repo）")
    args = parser.parse_args()

    if args.dry_run and not args.recalibrate:
        parser.error("--dry-run 需要与 --recalibrate 配合使用")
    if args.repos and not args.recalibrate:
        parser.error("--repos 需要与 --recalibrate 配合使用")

    actions = (args.patrol, args.sync_signals, args.validate, args.build_dashboard, args.recalibrate)
    if not any(actions):
        parser.print_help()
        return

    if args.recalibrate:
        repos_filter = {name for name in args.repos.split(",") if name.strip()}
        rc = recalibrate_scores(dry_run=args.dry_run, repos_filter=repos_filter)
        if rc != 0:
            sys.exit(rc)
    if args.patrol:
        rc = run_patrol()
        if rc != 0:
            sys.exit(rc)
    if args.sync_signals:
        sync_builder_signals()
    if args.validate:
        if not validate_db(strict=args.strict):
            sys.exit(1)
    if args.build_dashboard:
        build_dashboard_data()


if __name__ == "__main__":
    main()
