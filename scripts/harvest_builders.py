#!/usr/bin/env python3
"""
GitHub Trend Radar — 以仓找人 & 以人找冷门仓 自动扩库脚本（零第三方依赖，兼容 Python 3.9+）
功能：
  1. --harvest-builders : 从 db/seeds.json 的标杆仓中提取 Top 非 Bot 核心贡献者，
                          结合 OpenDigger OpenRank 算分并安全合并至 db/builders_index.json（不覆盖 S 级手动锁定）。
  2. --discover-gems    : 扫描 S/A 级人物近期 Public Events（过滤 ForkEvent 与配置仓），
                          发现新建原创仓与多人共同 Star 的冷门潜力仓，写入 memory/discovered_candidates.json。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from github_api import (
    GitHubAccessError,
    atomic_save_json,
    github_get_json,
    github_token_for_run,
    load_active_tombstones,
)

ROOT = Path(__file__).resolve().parent.parent
DB_DIR = ROOT / "db"
MEMORY_DIR = ROOT / "memory"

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
NOISE_REPO_PATTERNS = ("dotfiles", ".github", "awesome-", "homebrew-")


def load_json(path: Path, default=None):
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data):
    atomic_save_json(path, data)


def is_bot(login: str, user_type: str = "") -> bool:
    if not login:
        return True
    low = login.lower().strip()
    if user_type.lower() == "bot":
        return True
    if low in EXACT_BOT_LOGINS:
        return True
    return any(p in low for p in BOT_SUBSTRING_PATTERNS)


def is_noise_repo(repo_name: str) -> bool:
    low = repo_name.lower()
    return any(p in low for p in NOISE_REPO_PATTERNS)


def fetch_openrank(login: str):
    url = f"https://oss.open-digger.cn/github/{login}/openrank.json"
    req = urllib.request.Request(url, headers={"User-Agent": "github-trend-radar/1.1"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            monthly = sorted(
                ((k, v) for k, v in data.items() if re.match(r"^\d{4}-\d{2}$", k) and isinstance(v, (int, float))),
                key=lambda kv: kv[0],
            )
            if not monthly:
                return None
            recent = [v for _, v in monthly[-12:]]
            return round(sum(recent) / len(recent), 2)
    except Exception:
        return None


def compute_builder_tier(track_repos_count: int, openrank_avg: float | None, model_cfg: dict):
    w = model_cfg["builder_weighting"]["weights"]
    w_track = min(100.0, 55.0 + track_repos_count * 20.0)
    w_openrank = min(100.0, (openrank_avg or 0.0) * 4.0) if openrank_avg is not None else 45.0
    w_consistency = 65.0
    score = round(w["track_record"] * w_track + w["openrank"] * w_openrank + w["consistency_90d"] * w_consistency, 1)

    tiers = model_cfg["builder_weighting"]["tiers"]
    if score >= tiers["S"]["min_score"]:
        return score, "S", tiers["S"]["multiplier"]
    if score >= tiers["A"]["min_score"]:
        return score, "A", tiers["A"]["multiplier"]
    return score, "B", tiers["B"]["multiplier"]


def harvest_builders(top_n: int = 5) -> int:
    token = github_token_for_run()

    seeds = load_json(DB_DIR / "seeds.json", default={})
    model_cfg = load_json(DB_DIR / "scoring_model.json", default={})
    builders_idx = load_json(DB_DIR / "builders_index.json", default={"items": {}})
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    candidate_map: dict[str, set[str]] = {}
    ok_repos = 0
    errors = 0

    for seed in seeds.get("seed_repos", []):
        full_name = seed["full_name"]
        try:
            contribs, _ = github_get_json(f"https://api.github.com/repos/{full_name}/contributors?per_page=20", token)
            ok_repos += 1
            picked = 0
            for c in contribs:
                login = c.get("login", "")
                if not login or is_bot(login, c.get("type", "")):
                    continue
                candidate_map.setdefault(login, set()).add(full_name)
                picked += 1
                if picked >= top_n:
                    break
        except GitHubAccessError as exc:
            print(f"[ERROR] 以仓找人中止（status={exc.status}，已扫描 {ok_repos} 个仓库）：{exc}")
            return 2
        except Exception as exc:
            errors += 1
            print(f"[ERROR] 拉取 {full_name} 贡献者失败: {exc}")

    if ok_repos == 0 and errors > 0:
        print(f"[ERROR] 以仓找人失败（status=failed，成功 0 / 失败 {errors}）。")
        return 2

    added = 0
    for login, repos in candidate_map.items():
        existing = builders_idx["items"].get(login)
        if existing and existing.get("manual_lock"):
            existing["core_repos"] = sorted(set(existing.get("core_repos", [])) | repos)
            continue

        or_val = fetch_openrank(login)
        score, tier, mult = compute_builder_tier(len(repos), or_val, model_cfg)
        if existing:
            existing["core_repos"] = sorted(set(existing.get("core_repos", [])) | repos)
            existing["openrank_12m_avg"] = or_val if or_val is not None else existing.get("openrank_12m_avg")
            existing["builder_weight"] = score
            existing["tier"] = tier
            existing["weight_multiplier"] = mult
            existing["last_checked_at"] = today
        else:
            builders_idx["items"][login] = {
                "login": login,
                "name": login,
                "url": f"https://github.com/{login}",
                "tier": tier,
                "manual_lock": False,
                "builder_weight": score,
                "weight_multiplier": mult,
                "openrank_12m_avg": or_val,
                "core_repos": sorted(repos),
                "recent_signals_30d": [],
                "last_checked_at": today,
            }
            added += 1

    builders_idx["updated_at"] = today
    save_json(DB_DIR / "builders_index.json", builders_idx)
    print(f"[OK] 以仓找人完成（扫描成功 {ok_repos} / 失败 {errors}）：新增 {added} 位非 Bot 核心贡献者，当前人物库共 {len(builders_idx['items'])} 人。")
    return 0


def discover_gems() -> int:
    token = github_token_for_run()

    builders_idx = load_json(DB_DIR / "builders_index.json", default={"items": {}})
    repos_idx = load_json(DB_DIR / "repos_index.json", default={"items": {}})
    policy = load_json(DB_DIR / "lifecycle_policy.json", default={})
    active_tombstones = load_active_tombstones(DB_DIR)
    disc_cap = int((policy.get("capacity_caps") or {}).get("discovered_candidates_max", 30))
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    created_repos = []
    watch_counter: dict[str, set[str]] = {}
    ok_users = 0
    errors = 0

    for login, b in builders_idx.get("items", {}).items():
        if b.get("tier") not in ("S", "A"):
            continue
        try:
            events, _ = github_get_json(f"https://api.github.com/users/{login}/events/public?per_page=30", token)
            ok_users += 1
        except GitHubAccessError as exc:
            print(f"[ERROR] 以人找仓中止（status={exc.status}，已扫描 {ok_users} 人）：{exc}")
            return 2
        except Exception as exc:
            errors += 1
            print(f"[ERROR] 拉取 @{login} 动态失败: {exc}")
            continue

        for ev in events:
            etype = ev.get("type", "")
            repo_name = (ev.get("repo") or {}).get("name", "")
            if not repo_name or is_noise_repo(repo_name):
                continue

            if etype == "CreateEvent" and (ev.get("payload") or {}).get("ref_type") == "repository":
                if repo_name not in repos_idx.get("items", {}) and repo_name.lower() not in active_tombstones:
                    created_repos.append({
                        "full_name": repo_name,
                        "url": f"https://github.com/{repo_name}",
                        "builder": login,
                        "builder_tier": b.get("tier"),
                        "event_type": "created",
                        "observed_at": today,
                    })
            elif etype == "WatchEvent":
                if repo_name.lower() not in active_tombstones:
                    watch_counter.setdefault(repo_name, set()).add(login)

    if ok_users == 0 and errors > 0:
        print(f"[ERROR] 以人找仓失败（status=failed，成功 0 / 失败 {errors}）。")
        return 2

    co_starred = []
    for repo_name, logins in watch_counter.items():
        if len(logins) >= 2 and repo_name not in repos_idx.get("items", {}):
            co_starred.append({
                "full_name": repo_name,
                "url": f"https://github.com/{repo_name}",
                "builders": sorted(logins),
                "event_type": "co_starred",
                "observed_at": today,
            })

    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "status": "ok" if errors == 0 else "partial_degraded",
        "scanned_builders": ok_users,
        "error_count": errors,
        "new_repos_by_sa_builders": created_repos[:disc_cap],
        "co_starred_by_multiple_builders": co_starred[:disc_cap],
    }
    save_json(MEMORY_DIR / "discovered_candidates.json", out)
    print(f"[OK] 以人找仓完成（扫描 {ok_users} 人，失败 {errors}）：发现 {len(created_repos)} 个大牛新开仓，{len(co_starred)} 个多人共同 Star 仓，已写入 memory/discovered_candidates.json")
    return 0


def main():
    parser = argparse.ArgumentParser(description="Builder Graph 自动扩库与冷门发现脚本")
    parser.add_argument("--harvest-builders", action="store_true", help="从标杆仓提取非 Bot 核心贡献者写入 builders_index.json")
    parser.add_argument("--top-n", type=int, default=5, help="每个标杆仓提取前 N 位非 Bot 贡献者（默认 5）")
    parser.add_argument("--discover-gems", action="store_true", help="扫描 S/A 级人物近期动态，发现冷门潜力仓")
    args = parser.parse_args()

    if not (args.harvest_builders or args.discover_gems):
        parser.print_help()
        return

    if args.harvest_builders:
        rc = harvest_builders(top_n=args.top_n)
        if rc != 0:
            sys.exit(rc)
    if args.discover_gems:
        rc = discover_gems()
        if rc != 0:
            sys.exit(rc)


if __name__ == "__main__":
    main()
