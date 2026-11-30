#!/usr/bin/env python3
"""
GitHub Trend Radar v2.0 — 提纯知识库与私有决策账本统一解析器
零第三方依赖（兼容 macOS Python 3.9+），供 patrol_gatekeeper.py（看板打包与硬门禁）复用：
  1. strip_code_fences : 移除模板示例代码块，避免示例条目被误解析
  2. parse_insight_file: 按 `### <PREFIX>-NNN · 标题` 切分条目并解析标签/日期/来源/摘要/正文
  3. load_public_insights : 输出 {patterns, anti_patterns, trend_shifts} 统一契约（与看板前端对齐）
  4. load_private_decisions: 解析 private/decisions_ledger.md 的 DEC-xxx 条目（含 idea_id）
  5. collect_valid_distill_anchors: 汇总所有真实存在的提纯锚点，供墓碑 distilled_to 严格门禁校验
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_DIR = ROOT / "db"
INSIGHTS_DIR = DB_DIR / "insights"
DECISIONS_LEDGER_PATH = ROOT / "private" / "decisions_ledger.md"

CODE_FENCE_RE = re.compile(r"```[\s\S]*?```")
TAGS_RE = re.compile(r"^\s*-\s*\*\*(?:标签|涉及标签)\*\*[:：]\s*(.+)$", re.MULTILINE)
BACKTICK_RE = re.compile(r"`([^`]+)`")
IDEA_ID_RE = re.compile(r"idea-\d{8}-[a-z0-9-]+")
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}(?:\s*/\s*\d{4}-\d{2}-\d{2})?|\d{4}-\d{2}")
GENERIC_BULLET_RE = re.compile(r"^\s*-\s*\*\*[^*]+\*\*[:：]\s*(.+)$", re.MULTILINE)


def strip_code_fences(text: str) -> str:
    """Remove fenced code blocks (templates) so example entries never leak into the index."""
    return CODE_FENCE_RE.sub("", text)


def _bullet_value(body: str, labels: tuple[str, ...]) -> str:
    for label in labels:
        match = re.search(rf"^\s*-\s*\*\*{re.escape(label)}\*\*[:：]\s*(.+)$", body, re.MULTILINE)
        if match:
            return match.group(1).strip()
    return ""


def _parse_tags(body: str) -> list[str]:
    match = TAGS_RE.search(body)
    if not match:
        return []
    value = match.group(1)
    tokens = BACKTICK_RE.findall(value)
    if not tokens:
        tokens = [part for part in re.split(r"[·,，、/|]", value)]
    tags = []
    for token in tokens:
        cleaned = token.strip().strip("`").strip()
        if cleaned and cleaned not in tags:
            tags.append(cleaned)
    return tags


def _first_paragraph(body: str) -> str:
    for line in body.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("---"):
            return stripped
    return ""


def _parse_summary(body: str) -> str:
    for label in ("核心机制", "真实失效表现", "拐点观察", "最终推荐组合", "摘要"):
        value = _bullet_value(body, (label,))
        if value:
            return value
    match = GENERIC_BULLET_RE.search(body)
    if match:
        return match.group(1).strip()
    return _first_paragraph(body)


def _parse_dates(body: str, title: str) -> str:
    value = _bullet_value(
        body,
        (
            "首次提炼 / 最近验证",
            "首次记录 / 最近验证",
            "首次提炼/最近验证",
            "首次记录/最近验证",
            "日期",
        ),
    )
    if value:
        return value
    match = DATE_RE.search(f"{title}\n{body}")
    return match.group(0) if match else ""


def _parse_sources(body: str) -> str:
    return _bullet_value(body, ("证据来源", "印证项目 / 人物", "印证项目", "来源"))


def parse_insight_file(path: Path, prefix: str, rel_file: str) -> list[dict]:
    """Parse `### <prefix><digits> · title` entries from one markdown file."""
    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return []

    text = strip_code_fences(raw)
    heading = re.compile(
        rf"^###\s+({re.escape(prefix)}\d+)\s*[·:\-—]?\s*(.+?)\s*$",
        re.MULTILINE,
    )
    matches = list(heading.finditer(text))
    entries: list[dict] = []
    for index, match in enumerate(matches):
        body_start = match.end()
        body_end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[body_start:body_end].strip()
        entry_id = match.group(1)
        entries.append({
            "id": entry_id,
            "title": match.group(2).strip(),
            "tags": _parse_tags(body),
            "dates": _parse_dates(body, match.group(2)),
            "sources": _parse_sources(body),
            "summary": _parse_summary(body),
            "body_markdown": body,
            "file": rel_file,
            "anchor": f"{rel_file}#{entry_id}",
        })
    return entries


def load_public_insights(db_dir: Path | None = None) -> dict:
    """Return the public insights contract shared with the dashboard front end."""
    base = Path(db_dir) if db_dir else DB_DIR
    insights_dir = base / "insights"
    return {
        "patterns": parse_insight_file(insights_dir / "patterns.md", "PAT-", "db/insights/patterns.md"),
        "anti_patterns": parse_insight_file(insights_dir / "anti_patterns.md", "ANTI-", "db/insights/anti_patterns.md"),
        "trend_shifts": parse_insight_file(insights_dir / "trend_shifts.md", "SHIFT-", "db/insights/trend_shifts.md"),
    }


def load_private_decisions(root_dir: Path | None = None) -> list[dict]:
    """Parse the private decisions ledger into DEC entries enriched with idea_id."""
    base = Path(root_dir) if root_dir else ROOT
    rel_file = "private/decisions_ledger.md"
    entries = parse_insight_file(base / "private" / "decisions_ledger.md", "DEC-", rel_file)
    decisions = []
    for entry in entries:
        matched = IDEA_ID_RE.search(f"{entry['title']}\n{entry['body_markdown']}")
        decisions.append({
            "id": entry["id"],
            "title": entry["title"],
            "idea_id": matched.group(0) if matched else "",
            "summary": entry["summary"],
            "body_markdown": entry["body_markdown"],
            "file": rel_file,
            "anchor": entry["anchor"],
        })
    return decisions


def collect_valid_distill_anchors(root_dir: Path | None = None) -> set[str]:
    """Return every distill anchor that actually exists in the knowledge base or decisions ledger."""
    base = Path(root_dir) if root_dir else ROOT
    anchors: set[str] = set()
    for entries in load_public_insights(base / "db").values():
        anchors.update(entry["anchor"] for entry in entries)
    anchors.update(entry["anchor"] for entry in load_private_decisions(base))
    return anchors
