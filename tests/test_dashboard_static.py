"""Static and behavioral checks for the v2 offline dashboard."""

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "dashboard" / "index.html"

INLINE_SCRIPT_RE = re.compile(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", re.S | re.I)
SCRIPT_SRC_RE = re.compile(r"<script\b[^>]*\bsrc\s*=\s*[\"']([^\"']+)[\"']", re.I)
STYLESHEET_RE = re.compile(r"<link\b[^>]*\brel\s*=\s*[\"']stylesheet[\"'][^>]*>", re.I)
DATA_TAB_RE = re.compile(r'data-tab\s*=\s*"([^"]+)"')
PANEL_ID_RE = re.compile(r'id\s*=\s*"panel-([^"]+)"')

REQUIRED_TOKENS = (
    "escapeHtml",
    "safeUrl",
    "P1_extension_branch",
    "panel-insights",
    "panel-governance",
    "decisions_ledger",
    "tombstones",
    "research_frontier",
    "lifecycle_report",
)

MOCK_PUBLIC = {
    "generated_at": "2026-11-30 00:00 UTC",
    "seeds": {"seed_repos": [
        {"full_name": "seed/repo", "url": "https://github.com/seed/repo",
         "tier": "A", "category": "x", "focus": "f"},
        {"full_name": "Old/Repo", "url": "https://github.com/Old/Repo", "tier": "A"},
    ]},
    "repos_index": {"items": {"a/b": {
        "full_name": "a/b",
        "url": "https://github.com/a/b",
        "status": "indexed",
        "repo_score": 70,
        "score_breakdown": {"code": 70, "builder": 60, "demand": 80, "momentum": 90, "penalty": 0},
        "tags": ["<b>x</b>"],
        "one_liner": "o",
        "snapshot": {"stars": 10, "last_tag": "v1", "last_read_at": "2026-11-30"},
        "data_flags": ["no_releases"],
        "card_path": "db/repos/a__b.md",
    }}},
    "builders_index": {"items": {"u": {
        "login": "u", "name": "U", "url": "https://github.com/u", "tier": "S",
        "manual_lock": True, "builder_weight": 95, "weight_multiplier": 3,
        "core_repos": ["a/b"], "recent_signals_30d": [{"full_name": "a/b", "tags": ["t"]}],
    }}},
    "taxonomy": {"domains": {"d": {"label": "D", "canonical_tags": ["t"]}}},
    "trend_clusters": [],
    "run_logs": [{"timestamp": "2026-11-30", "mode": "daily", "cycle_number": 3,
                  "summary": "s", "circuit_breaker": {"open": False}}],
    "insights": {
        "patterns": [{"id": "PAT-001", "title": "<img src=x onerror=alert(1)>",
                      "tags": ["t"], "sources": "s", "dates": "2026",
                      "summary": "sum", "body_markdown": "body",
                      "file": "db/insights/patterns.md", "anchor": "db/insights/patterns.md#PAT-001"},
                     {"id": "PAT-002", "file": "db/insights/patterns.md", "anchor": "PAT-002"}],
        "anti_patterns": [],
        "trend_shifts": [],
    },
    "tombstones": {"items": {"old/repo": {
        "full_name": "old/repo", "purged_at": "2026-01-01",
        "reason": "upstream_archived",
        "summary_one_line": "<script>alert(2)</script>",
        "distilled_to": ["db/insights/patterns.md#PAT-001"],
        "reopen_if": ["x"], "cooldown_until": "2099-12-31",
    }}},
}

MOCK_PRIVATE = {
    "has_user_context": True,
    "ideas_index": {
        "user_focus_themes": ["focus"],
        "items": {"idea-1": {"acceptance_criteria": ["a1"], "non_goals": ["ng"], "brain_verdict": ""}},
    },
    "idea_matches": {"ideas": [{
        "idea_id": "idea-1",
        "title": "<img src=x onerror=alert(1)>",
        "priority": "P0",
        "summary": "s",
        "target_tags": ["t"],
        "coverage_pct": 75,
        "module_reports": [],
        "top_matches": [{"full_name": "a/b", "url": "https://github.com/a/b", "fit_score": 80}],
    }]},
    "worker_missions": {
        "missions": [], "total_missions": 0, "p2_paused_for_capacity": True,
        "counts_by_type": {"P0_idea_gap": 0, "P0_force_deep_read": 0, "P1_extension_branch": 0,
                           "P1_seed_patrol": 0, "P2_hidden_gem": 0},
    },
    "decisions_ledger": [{"id": "DEC-001", "title": "dec", "summary": "d", "body_markdown": "b"}],
    "tombstones": {"items": {"old/repo": {
        "full_name": "old/repo", "distilled_to": ["private/decisions_ledger.md#DEC-001"],
        "cooldown_until": "2099-12-31",
    }}},
    "discovered_candidates": {"new_repos_by_sa_builders": [], "co_starred_by_multiple_builders": []},
    "lifecycle_report": {
        "policy_version": "2.0.0",
        "date": "2026-11-30",
        "health_summary": {
            "active_repo_cards": 17, "active_repo_cards_max": 40,
            "builders_total": 74, "builders_max": 120, "tombstones_count": 1,
            "etag_cache_bytes": 32767, "etag_cache_cap_bytes": 2097152,
            "run_log_lines": 11, "run_log_cap": 60,
            "deprecated_prompts_present": ["prompts/00_x.md"],
        },
        "brain_maintenance_recommended": True,
        "brain_trigger_flags": ["purge_candidates_waiting(3)"],
        "distill_pending": [{"full_name": "x/y", "reasons": ["low_score"]}],
        "purge_approved": [],
        "recalibrate_first": [],
        "repo_assessments": [{
            "full_name": "a/b", "retention_score": 62.5,
            "retention_breakdown": {"idea": 0, "eco": 9, "graph": 20, "fresh": 10},
            "recommended_action": "active", "reasons": ["seed"], "status": "indexed",
        }],
    },
    "research_frontier": {
        "cycle_number": 5,
        "updated_at": "2026-11-30",
        "last_brain_maintenance_at": "2026-11-29",
        "circuit_breaker": {"open": True, "consecutive_strict_failures": 2, "reason": "gate fail"},
        "daily_worker_reads": {"date": "2026-11-30", "count": 2},
        "current_focus_themes": ["theme"],
        "recently_researched": [{"full_name": "a/b", "read_at": "2026-11-30", "score": 70, "takeaway": "tk"}],
        "key_discoveries": [{"title": "disc", "summary": "ds", "source_repos": ["a/b"], "distilled": False}],
        "extension_branches": [{"branch_id": "BR-1", "status": "proposed", "depth": 1,
                                "repos_consumed": 1, "budget_repos": 3,
                                "question": "q?", "parent_idea_id": "idea-1"}],
        "recent_pitfalls": ["pit"],
    },
}

DOM_STUB = r"""
const __els = new Map();
function __mk(id) {
  const cls = new Set();
  return {
    id, innerHTML: "", textContent: "", value: "", dataset: {}, style: {}, hidden: false,
    classList: {
      add: (c) => cls.add(c), remove: (c) => cls.delete(c), contains: (c) => cls.has(c),
      toggle: (c, on) => { ((on === undefined) ? !cls.has(c) : !!on) ? cls.add(c) : cls.delete(c); },
    },
    addEventListener() {}, appendChild() {}, remove() {}, select() {},
    querySelectorAll() { return []; },
  };
}
const document = {
  getElementById(id) { if (!__els.has(id)) __els.set(id, __mk(id)); return __els.get(id); },
  querySelectorAll() { return []; },
  createElement() { return __mk("tmp"); },
  addEventListener() {},
  body: { appendChild() {}, style: {} },
};
const window = globalThis;
Object.defineProperty(globalThis, "navigator", {
  value: { clipboard: { writeText: () => Promise.resolve() } }, configurable: true,
});
window.RADAR_DATA = __DATA__;
window.RADAR_PRIVATE_DATA = __PRIVATE__;
"""

ASSERT_HEAD = r"""
const api = window.__radarDashboard;
const __el = (id) => __els.get(id) || document.getElementById(id);
function __ok(cond, message) {
  if (!cond) { console.error("ASSERT FAIL: " + message); process.exitCode = 1; }
}
"""

ASSERT_PUBLIC = r"""
__ok(api && api.isPrivate === false, "public mode flag");
__ok(api.activeTab === "repos", "public default tab is repos");
__ok(__el("mode-pill").textContent.indexOf("公开只读模式") !== -1, "public mode pill");
__ok(api.escapeHtml("<img src=x onerror=alert(1)>") === "&lt;img src=x onerror=alert(1)&gt;", "escapeHtml");
__ok(api.safeUrl("javascript:alert(1)") === "#", "safeUrl rejects javascript");
__ok(api.safeUrl("https://github.com/a/b") === "https://github.com/a/b", "safeUrl allows https");
__ok(__el("kpi-strip").innerHTML.indexOf("提纯知识条目数") !== -1, "public KPI knowledge card");
__ok(__el("repo-grid").innerHTML.indexOf("a/b") !== -1, "public repo card rendered");
__ok(__el("repo-grid").innerHTML.includes("seed/repo"), "active pending seed rendered");
__ok(!__el("repo-grid").innerHTML.toLowerCase().includes("old/repo"), "tombstoned seed filtered case-insensitively");
__ok(__el("kpi-strip").innerHTML.includes("活跃种子仓 1 ·"), "active seed KPI excludes tombstone");
__ok(__el("repo-grid").innerHTML.indexOf("&lt;b&gt;x&lt;/b&gt;") !== -1, "repo tags escaped");
__ok(__el("repo-grid").innerHTML.indexOf("<b>x</b>") === -1, "repo tags not injected");
__ok(__el("insights-list").innerHTML.indexOf("PAT-001") !== -1, "pattern rendered publicly");
__ok(__el("insights-list").innerHTML.includes("db/insights/patterns.md#PAT-001"), "full anchor retained");
__ok(__el("insights-list").innerHTML.includes("db/insights/patterns.md#PAT-002"), "bare anchor joined with file");
__ok(!__el("insights-list").innerHTML.includes("#db/insights/"), "full anchor path written only once");
__ok(!__el("insights-list").innerHTML.includes("private/decisions_ledger.md#DEC-001"), "private anchor absent in public view");
__ok(__el("insights-list").innerHTML.indexOf("old/repo") !== -1, "tombstone rendered publicly");
__ok(__el("insights-list").innerHTML.indexOf("&lt;img src=x") !== -1, "insight title escaped");
__ok(__el("insights-list").innerHTML.indexOf("&lt;script&gt;alert(2)&lt;/script&gt;") !== -1, "tombstone summary escaped");
__ok(__el("insights-list").innerHTML.indexOf("<script>alert(2)</script>") === -1, "tombstone summary not injected");
__ok(__el("governance-body").innerHTML.indexOf("仅本地私有模式可见") !== -1, "public governance notice");
__ok(__el("ideas-list").innerHTML.indexOf("公开展示模式") !== -1, "public ideas notice");
"""

ASSERT_PRIVATE = r"""
__ok(api && api.isPrivate === true, "private mode flag");
__ok(api.activeTab === "ideas", "private default tab is ideas");
__ok(__el("mode-pill").textContent.indexOf("私有模式") !== -1, "private mode pill");
__ok(__el("cycle-pill").textContent === "Cycle #5", "cycle pill");
__ok(__el("breaker-pill").textContent.indexOf("已熔断") !== -1, "breaker pill");
__ok(__el("alert-banners").innerHTML.indexOf("质量熔断已打开") !== -1, "breaker banner");
__ok(__el("alert-banners").innerHTML.indexOf("复制 Brain 维护触发词") !== -1, "brain copy button");
__ok(__el("alert-banners").innerHTML.indexOf("复制 Worker 执行触发词") !== -1, "worker copy button");
__ok(__el("kpi-strip").innerHTML.indexOf("活跃想法锚点") !== -1, "private KPI idea card");
__ok(__el("ideas-list").innerHTML.indexOf("&lt;img src=x") !== -1, "idea title escaped");
__ok(__el("ideas-list").innerHTML.indexOf("<img src=x onerror") === -1, "idea title not injected");
__ok(__el("ideas-list").innerHTML.indexOf("待 Brain 收口") !== -1, "pending brain badge");
__ok(__el("capacity-notice").innerHTML.indexOf("容量保护已生效") !== -1, "capacity notice");
__ok(__el("repo-grid").innerHTML.indexOf("留存 62.5") !== -1, "retention badge");
__ok(__el("insights-list").innerHTML.indexOf("DEC-001") !== -1, "decision rendered");
__ok(__el("insights-list").innerHTML.includes("private/decisions_ledger.md#DEC-001"), "private tombstone keeps its decision anchor");
__ok(__el("insights-list").innerHTML.indexOf("PAT-001") !== -1, "pattern rendered");
__ok(__el("governance-body").innerHTML.indexOf("BR-1") !== -1, "extension branch");
__ok(__el("governance-body").innerHTML.indexOf("distill_pending") !== -1, "distill pending list");
__ok(__el("builder-grid").innerHTML.indexOf("manual_lock") !== -1, "manual lock badge");
api.openDrawer("a/b");
__ok(__el("drawer-body").innerHTML.indexOf("db/repos/a__b.md") !== -1, "drawer card path");
__ok(__el("drawer-body").innerHTML.indexOf("RetentionScore") !== -1, "drawer retention section");
__ok(__el("drawer-body").innerHTML.indexOf("code") !== -1, "drawer score bars");
api.closeDrawer();
"""


def inline_scripts(source):
    return "\n".join(match.group(1) for match in INLINE_SCRIPT_RE.finditer(source))


def run_node(script_text, check_only=False):
    node = shutil.which("node")
    if not node:
        raise unittest.SkipTest("node is not available")
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "dashboard_check.js"
        path.write_text(script_text, encoding="utf-8")
        args = [node, "--check", str(path)] if check_only else [node, str(path)]
        return subprocess.run(args, capture_output=True, text=True, timeout=60)


class DashboardStaticTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = INDEX.read_bytes()
        cls.source = cls.raw.decode("utf-8")

    def test_index_exists_and_is_valid_utf8(self):
        self.assertTrue(INDEX.is_file())
        self.assertIn("<!DOCTYPE html>", self.source)

    def test_no_external_script_or_stylesheet_dependency(self):
        script_srcs = SCRIPT_SRC_RE.findall(self.source)
        self.assertIn("data.js", script_srcs)
        self.assertIn("private_data.js", script_srcs)
        for src in script_srcs:
            self.assertNotRegex(src, r"^(?:https?:)?//", "external script dependency: %s" % src)
        for tag in STYLESHEET_RE.findall(self.source):
            self.assertNotRegex(tag, r"https?://", "external stylesheet dependency: %s" % tag)
        self.assertNotRegex(self.source, r"<script[^>]*src\s*=\s*[\"'](?:https?:)?//")
        self.assertNotRegex(self.source, r"@import\s+url\(\s*[\"']?https?:")

    def test_data_tab_buttons_match_panels(self):
        tabs = set(DATA_TAB_RE.findall(self.source))
        panels = set(PANEL_ID_RE.findall(self.source))
        self.assertEqual(len(tabs), 7)
        self.assertSetEqual(tabs, panels)

    def test_required_v2_capabilities_present(self):
        for token in REQUIRED_TOKENS:
            with self.subTest(token=token):
                self.assertIn(token, self.source)

    def test_inline_javascript_syntax(self):
        js = inline_scripts(self.source)
        self.assertTrue(js.strip())
        result = run_node(js, check_only=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def harness(self, data, private, assertions):
        return (
            DOM_STUB.replace("__DATA__", json.dumps(data, ensure_ascii=False))
            .replace("__PRIVATE__", "null" if private is None else json.dumps(private, ensure_ascii=False))
            + "\n"
            + inline_scripts(self.source)
            + "\n"
            + ASSERT_HEAD
            + assertions
            + '\nif (process.exitCode !== 1) console.log("HARNESS_OK");\n'
        )

    def test_public_mode_renders_without_private_data(self):
        result = run_node(self.harness(MOCK_PUBLIC, None, ASSERT_PUBLIC))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("HARNESS_OK", result.stdout)

    def test_private_mode_renders_with_mocks(self):
        result = run_node(self.harness(MOCK_PUBLIC, MOCK_PRIVATE, ASSERT_PRIVATE))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("HARNESS_OK", result.stdout)


if __name__ == "__main__":
    unittest.main()
