#!/usr/bin/env python3
"""GitHub Trend Radar — 公私双轨开源导出脚本（v2.0 · AI-Agent-Readable）。

生成两类公开产物：
  1. llms.txt          : 面向外部 AI Agent 的极简入口（趋势 + 提纯知识 + 墓碑避坑）
  2. public_trends.json: Schema github-trend-radar-public/v2.0 的公开趋势汇总

只读取公开层（db/repos_index.json、db/builders_index.json、db/scoring_model.json、
db/lifecycle_policy.json、db/insights/*.md、db/tombstones.json），任何 private/ 或
db/ideas/ 锚点在落盘前都会被过滤。写入使用原子替换，且不含任何永久删除 API。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from github_api import atomic_write_text as _atomic_write_text

DEFAULT_ROOT = Path(__file__).resolve().parent.parent
PUBLIC_SCHEMA = "github-trend-radar-public/v2.0"

INSIGHT_KINDS = (
    # (JSON key, 文件名, 条目前缀, 摘要字段优先级)
    ("patterns", "patterns.md", "PAT", ("核心机制", "适用场景")),
    ("anti_patterns", "anti_patterns.md", "ANTI", ("真实失效表现", "常见错误假设", "正确规避做法")),
    ("trend_shifts", "trend_shifts.md", "SHIFT", ("拐点观察", "FDE 行动含义", "印证项目 / 人物")),
)

_HEADING_RE = re.compile(
    r"^#{2,4}[ \t]+(?P<id>(?:PAT|ANTI|SHIFT)-\d+)"
    r"(?:\s*[·•:：\-—]\s*)?(?P<title>.*)$"
)
_FIELD_RE = re.compile(r"^[ \t]*[-*][ \t]+\*\*(?P<label>[^*]+)\*\*[ \t]*[：:][ \t]*(?P<value>.*)$")
_TAG_SPLIT_RE = re.compile(r"[·、,，;；|]")

_PRIVATE_LEAK_RE = re.compile(
    r"(?:private/[\w.@%+\-/]*"
    r"|db/ideas/[\w.@%+\-/]+"
    r"|/(?:Users|home)/[^/\s]+(?:/[\w.@%+\-.~]*)*)"
)


# ---------------------------------------------------------------------------
# 基础工具
# ---------------------------------------------------------------------------

def load_json(path: Path, default=None):
    if not path.exists():
        return default
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _sanitize(value):
    """递归去除私有路径/本机家目录引用，确保输出对公开层安全。"""
    if isinstance(value, str):
        return _PRIVATE_LEAK_RE.sub("[redacted]", value)
    if isinstance(value, list):
        return [_sanitize(v) for v in value]
    if isinstance(value, dict):
        return {k: _sanitize(v) for k, v in value.items()}
    return value


def _plain(text: str) -> str:
    text = re.sub(r"\*\*|__|`", "", text or "")
    return re.sub(r"\s+", " ", text).strip()


def _tokens(value: str) -> list:
    found = re.findall(r"`([^`]+)`", value or "")
    if found:
        return [_plain(t) for t in found if _plain(t)]
    return [_plain(t) for t in _TAG_SPLIT_RE.split(value or "") if _plain(t)]


def _strip_fenced_code(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"~~~.*?~~~", "", text, flags=re.S)
    return text


# ---------------------------------------------------------------------------
# 公开知识提纯层 db/insights/*.md
# ---------------------------------------------------------------------------

def _parse_insight_entries(text: str, id_prefix: str, kinds_spec: tuple) -> list:
    """解析单个 insights 文件中的条目；代码围栏模板已剥离。"""
    lines = _strip_fenced_code(text).splitlines()
    raw_entries = []
    current = None
    current_label = None

    def flush():
        nonlocal current
        if current is not None and current["id"].startswith(id_prefix + "-"):
            raw_entries.append(current)
        current = None

    for line in lines:
        heading = _HEADING_RE.match(line)
        if heading:
            flush()
            current = {
                "id": heading.group("id").strip(),
                "title": _plain(heading.group("title")) or heading.group("id").strip(),
                "fields": {},
            }
            current_label = None
            continue
        if line.startswith("#"):
            flush()
            current_label = None
            continue
        if current is None:
            continue
        field = _FIELD_RE.match(line)
        if field:
            current_label = _plain(field.group("label"))
            current["fields"][current_label] = field.group("value").strip()
        elif current_label and line.strip() and line[:1] in (" ", "\t"):
            current["fields"][current_label] += " " + line.strip()
        elif not line.strip():
            current_label = None
    flush()

    summary_labels = kinds_spec
    entries = []
    for item in raw_entries:
        fields = item["fields"]
        summary = ""
        for label in summary_labels:
            if fields.get(label):
                summary = fields[label]
                break
        if not summary:
            summary = next((v for v in fields.values() if v.strip()), "")
        tag_value = fields.get("标签") or fields.get("涉及标签") or ""
        source_value = (
            fields.get("证据来源")
            or fields.get("印证项目 / 人物")
            or fields.get("印证项目")
            or fields.get("来源")
            or ""
        )
        entries.append(
            {
                "id": item["id"],
                "title": item["title"],
                "tags": _tokens(tag_value),
                "sources": _tokens(source_value),
                "summary": _plain(summary),
            }
        )
    return entries


def collect_insights(root: Path) -> dict:
    """返回 {'patterns': [...], 'anti_patterns': [...], 'trend_shifts': [...]}，条目带 anchor。"""
    insights_dir = root / "db" / "insights"
    result = {key: [] for key, _, _, _ in INSIGHT_KINDS}
    for key, filename, prefix, summary_labels in INSIGHT_KINDS:
        path = insights_dir / filename
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        entries = _parse_insight_entries(text, prefix, summary_labels)
        for entry in entries:
            entry["anchor"] = "db/insights/%s#%s" % (filename, entry["id"])
        result[key] = entries
    return result


# ---------------------------------------------------------------------------
# 公开墓碑账本 db/tombstones.json
# ---------------------------------------------------------------------------

def _is_public_anchor(anchor: str) -> bool:
    anchor = (anchor or "").strip()
    if not anchor:
        return False
    lowered = anchor.lower()
    if lowered.startswith("private/") or lowered.startswith("db/ideas/"):
        return False
    if _PRIVATE_LEAK_RE.search(anchor):
        return False
    return True


def collect_tombstones(root: Path) -> list:
    data = load_json(root / "db" / "tombstones.json", default={}) or {}
    raw_items = data.get("items", {})
    if isinstance(raw_items, dict):
        iterable = []
        for key, value in raw_items.items():
            item = dict(value or {})
            item.setdefault("full_name", key)
            iterable.append(item)
    elif isinstance(raw_items, list):
        iterable = [dict(value or {}) for value in raw_items]
    else:
        iterable = []

    exported = []
    for item in iterable:
        full_name = item.get("full_name") or ""
        if not full_name:
            continue
        distilled_raw = item.get("distilled_to") or []
        if isinstance(distilled_raw, str):
            distilled_raw = [distilled_raw]
        distilled = [str(a).strip() for a in distilled_raw if _is_public_anchor(str(a))]
        reopen_raw = item.get("reopen_if") or []
        if isinstance(reopen_raw, str):
            reopen_raw = [reopen_raw]
        exported.append(
            {
                "full_name": full_name,
                "reason": item.get("reason"),
                "superseded_by": item.get("superseded_by"),
                "distilled_to": distilled,
                "summary_one_line": item.get("summary_one_line"),
                "reopen_if": [str(x) for x in reopen_raw],
                "cooldown_until": item.get("cooldown_until"),
            }
        )
    exported.sort(key=lambda x: x["full_name"])
    return exported


# ---------------------------------------------------------------------------
# 趋势簇与公开主体
# ---------------------------------------------------------------------------

def compute_public_clusters(builders_idx: dict, scoring: dict) -> list:
    window_days = int(scoring.get("builder_weighting", {}).get("trend_cluster", {}).get("window_days", 30))
    cutoff_str = (datetime.now(timezone.utc) - timedelta(days=window_days)).strftime("%Y-%m-%d")
    threshold = scoring.get("builder_weighting", {}).get("trend_cluster", {}).get("min_unique_builder_weight_sum", 6.0)

    tag_builders = {}
    for login, b in builders_idx.get("items", {}).items():
        mult = float(b.get("weight_multiplier", 1.0))
        for sig in b.get("recent_signals_30d", []):
            if (sig.get("observed_at") or "9999-99-99") < cutoff_str:
                continue
            for t in sig.get("tags", []):
                tag_builders.setdefault(t, {})[login] = mult

    clusters = []
    for tag, bmap in tag_builders.items():
        w_sum = round(sum(bmap.values()), 1)
        if w_sum >= threshold:
            clusters.append({
                "tag": tag,
                "weight_sum": w_sum,
                "builders": sorted(bmap.keys()),
            })
    clusters.sort(key=lambda x: x["weight_sum"], reverse=True)
    return clusters


# ---------------------------------------------------------------------------
# 组装与渲染
# ---------------------------------------------------------------------------

def build_public_payload(root: Path) -> tuple:
    db_dir = root / "db"
    repos_idx = load_json(db_dir / "repos_index.json", default={"items": {}}) or {}
    builders_idx = load_json(db_dir / "builders_index.json", default={"items": {}}) or {}
    scoring = load_json(db_dir / "scoring_model.json", default={}) or {}
    policy = load_json(db_dir / "lifecycle_policy.json", default={}) or {}

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    repos = sorted(
        repos_idx.get("items", {}).values(),
        key=lambda x: (x.get("repo_score") or 0),
        reverse=True,
    )
    builders = sorted(
        builders_idx.get("items", {}).values(),
        key=lambda x: (x.get("builder_weight") or 0),
        reverse=True,
    )

    public_repos = [
        {
            "full_name": r.get("full_name"),
            "url": r.get("url"),
            "status": r.get("status"),
            "repo_type": r.get("repo_type", "code_runtime"),
            "repo_score": r.get("repo_score"),
            "score_breakdown": r.get("score_breakdown", {}),
            "tags": r.get("tags", []),
            "one_liner": r.get("one_liner", ""),
            "stars": (r.get("snapshot") or {}).get("stars"),
            "last_tag": (r.get("snapshot") or {}).get("last_tag"),
            "last_read_at": (r.get("snapshot") or {}).get("last_read_at"),
        }
        for r in repos
        if r.get("status") in ("indexed", "hidden_gem_queue")
    ]

    public_builders = [
        {
            "login": b.get("login"),
            "name": b.get("name"),
            "url": b.get("url"),
            "tier": b.get("tier"),
            "weight_multiplier": b.get("weight_multiplier"),
            "core_repos": b.get("core_repos", []),
        }
        for b in builders
        if b.get("tier") in ("S", "A")
    ]

    trend_clusters = compute_public_clusters(builders_idx, scoring)
    insights = collect_insights(root)
    tombstones = collect_tombstones(root)

    payload = {
        "schema": PUBLIC_SCHEMA,
        "updated_at": today,
        "scoring_version": scoring.get("version", "1.1.0"),
        "lifecycle_policy_version": policy.get("version", "unknown"),
        "scoring_summary": scoring.get("repo_scoring", {}).get("weights", {}),
        "indexed_repos_count": len(public_repos),
        "trend_clusters_30d": trend_clusters,
        "top_repos": public_repos,
        "key_builders": public_builders,
        "insights_summary": {
            "counts": {key: len(items) for key, items in insights.items()},
            "patterns": insights["patterns"],
            "anti_patterns": insights["anti_patterns"],
            "trend_shifts": insights["trend_shifts"],
        },
        "tombstones_summary": {
            "count": len(tombstones),
            "items": tombstones,
        },
    }
    payload = _sanitize(payload)
    stats = {
        "repos": len(public_repos),
        "builders": len(public_builders),
        "clusters": len(trend_clusters),
        "patterns": len(insights["patterns"]),
        "anti_patterns": len(insights["anti_patterns"]),
        "trend_shifts": len(insights["trend_shifts"]),
        "tombstones": len(tombstones),
        "updated_at": today,
    }
    return payload, stats


def _truncate(text: str, limit: int = 160) -> str:
    text = _plain(text)
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def render_llms_txt(payload: dict) -> str:
    today = payload["updated_at"]
    clusters = payload.get("trend_clusters_30d", [])
    repos = payload.get("top_repos", [])
    builders = payload.get("key_builders", [])
    insights = payload.get("insights_summary", {})
    tombstones = payload.get("tombstones_summary", {})

    lines = [
        "# GitHub Trend Radar (AI-Agent-Readable Index)",
        "",
        "> Last Updated: %s" % today,
        "> Schema: %s" % payload.get("schema"),
        "> Purpose: Anti-star-farming AI open-source trend radar, high-signal repo index, weighted builder graph, distilled engineering insights, and purged-repo tombstones.",
        "",
        "## Machine-Readable Endpoints",
        "- `public_trends.json`: Full sanitized trend index (repos, scores, tags, trend clusters, key builders, insights, tombstones).",
        "- `db/scoring_model.json`: Transparent multi-dimensional scoring weights and re-read gatekeeper rules.",
        "- `db/lifecycle_policy.json`: Retention scoring, distillation-before-delete policy, and capacity caps.",
        "- `db/taxonomy.json`: Controlled capability taxonomy.",
        "- `db/insights/patterns.md`, `anti_patterns.md`, `trend_shifts.md`: Distilled reusable engineering patterns and paradigm shifts.",
        "- `db/tombstones.json`: Purged/rejected repository ledger with explicit reopen criteria.",
        "",
    ]

    if clusters:
        lines.append("## Emerging Trend Clusters (30d)")
        for c in clusters[:10]:
            lines.append(
                "- `#%s` (Weight Sum: %s | Builders: %s)"
                % (c["tag"], c["weight_sum"], ", ".join("@" + b for b in c["builders"]))
            )
        lines.append("")

    lines.append("## Top Indexed Repositories")
    if repos:
        for r in repos[:20]:
            tags = ", ".join(r.get("tags") or [])
            lines.append(
                "- [%s](%s) (Score: %s | Type: %s | Tags: %s): %s"
                % (r["full_name"], r["url"], r["repo_score"], r["repo_type"], tags, r["one_liner"])
            )
    else:
        lines.append("- (Pending first patrol run — see `db/seeds.json` for initial 16 benchmark repos.)")
    lines.append("")

    lines.append("## High-Weight Builders (S / A Tier)")
    if builders:
        for b in builders[:20]:
            lines.append(
                "- [@%s](%s) (%s-Tier, %sx): %s"
                % (b["login"], b["url"], b["tier"], b["weight_multiplier"], ", ".join((b.get("core_repos") or [])[:3]))
            )
    else:
        lines.append("- (No S/A tier builders exported yet.)")
    lines.append("")

    lines.append("## Distilled Engineering Insights (V1 / V2 / V4)")
    section_specs = (
        ("Reusable Architecture Patterns (V1 · PAT)", insights.get("patterns", [])),
        ("Verified Anti-Patterns (V2 · ANTI)", insights.get("anti_patterns", [])),
        ("Cross-Repo Paradigm Shifts (V4 · SHIFT)", insights.get("trend_shifts", [])),
    )
    has_insight = any(items for _, items in section_specs)
    if not has_insight:
        lines.append("- (No distilled insights yet — see `db/insights/README.md` for the V1~V5 curation standard.)")
        lines.append("")
    else:
        for heading, items in section_specs:
            if not items:
                continue
            lines.append("### %s" % heading)
            for item in items:
                lines.append("- `%s` %s: %s" % (item["id"], item["title"], _truncate(item["summary"], 160)))
            lines.append("")

    lines.append("## Purged / Tombstoned Repositories")
    tombstone_items = tombstones.get("items", [])
    if tombstone_items:
        for item in tombstone_items:
            bits = ["Reason: %s" % (item.get("reason") or "unknown")]
            if item.get("cooldown_until"):
                bits.append("Cooldown until: %s" % item["cooldown_until"])
            if item.get("superseded_by"):
                bits.append("Superseded by: %s" % item["superseded_by"])
            if item.get("distilled_to"):
                bits.append("Distilled to: %s" % ", ".join(item["distilled_to"]))
            summary = _truncate(item.get("summary_one_line") or "", 140)
            if summary:
                bits.append(summary)
            lines.append("- `%s` (%s)" % (item.get("full_name"), " | ".join(bits)))
    else:
        lines.append("- (No tombstones yet — every indexed repository is still under active observation.)")
    lines.append("")

    return "\n".join(lines)


def export_public(root=None, dry_run: bool = False) -> dict:
    root = Path(root) if root is not None else DEFAULT_ROOT
    payload, stats = build_public_payload(root)
    json_text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    llms_text = render_llms_txt(payload)

    if not dry_run:
        _atomic_write_text(root / "public_trends.json", json_text)
        _atomic_write_text(root / "llms.txt", llms_text)

    summary = (
        "%d 个公开项目，%d 位人物，%d 个趋势簇，"
        "%d 条模式 / %d 条反模式 / %d 条范式拐点，%d 条墓碑"
        % (
            stats["repos"],
            stats["builders"],
            stats["clusters"],
            stats["patterns"],
            stats["anti_patterns"],
            stats["trend_shifts"],
            stats["tombstones"],
        )
    )
    if dry_run:
        print("[DRY-RUN] 未写入磁盘：public_trends.json (schema %s) 与 llms.txt 将包含 %s" % (PUBLIC_SCHEMA, summary))
    else:
        print("[OK] 已导出公开版文件：llms.txt 与 public_trends.json（%s）" % summary)
    return stats


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="导出 AI-Agent-Readable 公开版 llms.txt 与 public_trends.json")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="项目根目录（默认脚本所在仓库根目录）")
    parser.add_argument("--dry-run", action="store_true", help="只打印统计摘要，不落盘")
    args = parser.parse_args(argv)
    export_public(Path(args.root), dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
