"""Offline unit tests for the v2.0 deterministic engine core (Track A).

All cases run inside temporary sandboxes: no network requests and no writes to
the real db/ or memory/ trees.
"""

import contextlib
import io
import json
import os
import stat
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import cycle_orchestrator as cycle
import github_api as gh
import idea_radar as radar
import insights_parser as parser
import lifecycle_manager as lifecycle
import lifecycle_scan as scan
import patrol_gatekeeper as patrol
import prompt_compiler as compiler


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


REAL_SCORING = read_json(REPO_ROOT / "db" / "scoring_model.json")
REAL_POLICY = read_json(REPO_ROOT / "db" / "lifecycle_policy.json")
REPO_SCORING = REAL_SCORING["repo_scoring"]
REREAD_TRIGGERS = REAL_SCORING["reread_triggers"]


class SandboxCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for rel in ("db/insights", "db/repos", "db/ideas", "memory", "dashboard", "private", "prompts/runtime"):
            (self.root / rel).mkdir(parents=True, exist_ok=True)

    def db(self, *parts: str) -> Path:
        return self.root.joinpath("db", *parts)

    def memory(self, *parts: str) -> Path:
        return self.root.joinpath("memory", *parts)


class InsightsParserTest(SandboxCase):
    def setUp(self):
        super().setUp()
        write_text(
            self.db("insights", "patterns.md"),
            "# 可复用架构原语库\n\n"
            "## 条目模板\n\n"
            "```markdown\n"
            "### PAT-001 · 模板示例\n"
            "- **标签**：`template`\n"
            "```\n\n"
            "---\n\n"
            "## 已提纯模式清单\n\n"
            "### PAT-007 · 分级缓存键去重\n\n"
            "- **标签**：`caching` · `embedding`\n"
            "- **首次提炼 / 最近验证**：2026-10-01 / 2026-11-20\n"
            "- **证据来源**：`acme/pipeline`（src/cache.py 去重逻辑）\n"
            "- **核心机制**：先按内容哈希与模型版本拼缓存键，再查持久层，避免重复 OCR 与 Embedding。\n"
            "- **适用场景**：多模态重跑。\n"
            "- **工程代价与边界**：需要缓存版本迁移。\n",
        )
        write_text(
            self.db("insights", "anti_patterns.md"),
            "### ANTI-001 · SSE 工具调用断帧\n\n"
            "- **标签**：`streaming` · `tool-calling`\n"
            "- **首次记录 / 最近验证**：2026-11-01 / 2026-11-25\n"
            "- **证据来源**：`acme/gateway`（#1234）\n"
            "- **常见错误假设**：工具参数一定在单帧内完整到达。\n"
            "- **真实失效表现**：长参数被截断导致客户端解析失败。\n"
            "- **正确规避做法**：按事件聚合后再解析。\n",
        )
        write_text(
            self.db("insights", "trend_shifts.md"),
            "### SHIFT-001 · 单模型 → 网关多模型（2026-11）\n"
            "- **涉及标签**：`mcp-gateway` · `observability`\n"
            "- **印证项目 / 人物**：`acme/a`、`acme/b`\n"
            "- **拐点观察**：企业入口从直连单模型迁移到可替换网关。\n"
            "- **FDE 行动含义**：默认按可替换适配器设计。\n",
        )
        write_text(
            self.root / "private" / "decisions_ledger.md",
            "### DEC-001 · 多客户端模型网关协议回归（2026-11-28）\n"
            "- **原 Idea ID**：`idea-20261128-gateway-contracts`（优先级 `P0`）\n"
            "- **最终推荐组合**：`acme/a` + `acme/b`\n"
            "- **必须自研 / 二次改造的胶水层**：协议回放器\n"
            "- **Kill List（明确淘汰及理由）**：`acme/c` 过重\n"
            "- **复核触发条件**：协议大版本变化\n",
        )

    def test_ignores_code_block_templates(self):
        self.assertNotIn("### PAT-001", parser.strip_code_fences(
            self.db("insights", "patterns.md").read_text(encoding="utf-8")
        ))

    def test_public_insights_contract(self):
        insights = parser.load_public_insights(self.root / "db")
        self.assertEqual(list(insights.keys()), ["patterns", "anti_patterns", "trend_shifts"])

        patterns = insights["patterns"]
        self.assertEqual(len(patterns), 1)
        pattern = patterns[0]
        self.assertEqual(pattern["id"], "PAT-007")
        self.assertEqual(pattern["title"], "分级缓存键去重")
        self.assertEqual(pattern["tags"], ["caching", "embedding"])
        self.assertIn("2026-10-01", pattern["dates"])
        self.assertIn("acme/pipeline", pattern["sources"])
        self.assertTrue(pattern["summary"].startswith("先按内容哈希"))
        self.assertIn("核心机制", pattern["body_markdown"])
        self.assertEqual(pattern["file"], "db/insights/patterns.md")
        self.assertEqual(pattern["anchor"], "db/insights/patterns.md#PAT-007")

        anti = insights["anti_patterns"][0]
        self.assertEqual(anti["id"], "ANTI-001")
        self.assertIn("长参数被截断", anti["summary"])

        shift = insights["trend_shifts"][0]
        self.assertEqual(shift["id"], "SHIFT-001")
        self.assertIn("拐点观察", shift["body_markdown"])
        self.assertIn("2026-11", shift["dates"])

    def test_private_decisions_and_anchor_collection(self):
        decisions = parser.load_private_decisions(self.root)
        self.assertEqual(len(decisions), 1)
        decision = decisions[0]
        self.assertEqual(decision["id"], "DEC-001")
        self.assertEqual(decision["idea_id"], "idea-20261128-gateway-contracts")
        self.assertEqual(decision["anchor"], "private/decisions_ledger.md#DEC-001")
        self.assertNotIn("tags", decision)

        anchors = parser.collect_valid_distill_anchors(self.root)
        self.assertEqual(
            anchors,
            {
                "db/insights/patterns.md#PAT-007",
                "db/insights/anti_patterns.md#ANTI-001",
                "db/insights/trend_shifts.md#SHIFT-001",
                "private/decisions_ledger.md#DEC-001",
            },
        )

    def test_missing_files_and_entries_degrade_gracefully(self):
        empty = self.root / "empty"
        self.assertEqual(parser.parse_insight_file(empty / "nope.md", "PAT-", "x.md"), [])
        write_text(empty / "patterns.md", "### PAT-001 · 缺字段条目\n\n只有一句正文。\n")
        entries = parser.parse_insight_file(empty / "patterns.md", "PAT-", "x.md")
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["tags"], [])
        self.assertEqual(entries[0]["dates"], "")
        self.assertEqual(entries[0]["sources"], "")
        self.assertEqual(entries[0]["summary"], "只有一句正文。")


class GitHubApiTest(SandboxCase):
    def test_atomic_writers_set_mode_from_destination(self):
        for relative_path, mode in {
            "private/notes/note.md": 0o600,
            "dashboard/private_data.js": 0o600,
            "db/ideas/ideas_index.json": 0o600,
            "db/ideas/20990101-draft.md": 0o600,
            "memory/worker_missions.json": 0o600,
            "prompts/runtime/worker_next_run.md": 0o600,
            "db/ideas/_schema.json": 0o644,
            "db/repos_index.json": 0o644,
            "memory/run_log.jsonl": 0o644,
            "dashboard/data.js": 0o644,
        }.items():
            with self.subTest(path=relative_path):
                target = self.root / relative_path
                write_text(target, "old")
                target.chmod(0o777)
                gh.atomic_save_json(target, {"value": 1})
                self.assertEqual(stat.S_IMODE(target.stat().st_mode), mode)
                gh.atomic_write_text(target, "new")
                self.assertEqual(stat.S_IMODE(target.stat().st_mode), mode)

    def test_atomic_write_text_writes_and_replaces(self):
        target = self.root / "db" / "note.txt"
        gh.atomic_write_text(target, "first\n")
        self.assertEqual(target.read_text(encoding="utf-8"), "first\n")
        gh.atomic_write_text(target, "second\n")
        self.assertEqual(target.read_text(encoding="utf-8"), "second\n")

    def test_atomic_write_text_failure_keeps_original(self):
        target = self.root / "db" / "keep.txt"
        gh.atomic_write_text(target, "original\n")
        with patch.object(gh.tempfile, "NamedTemporaryFile", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                gh.atomic_write_text(target, "broken\n")
        self.assertEqual(target.read_text(encoding="utf-8"), "original\n")

    def test_safe_trash_rejects_unsafe_paths(self):
        allowed = self.db("ideas")
        outside = self.root / "elsewhere.txt"
        write_text(outside, "x")
        with self.assertRaises(ValueError):
            gh.safe_trash_file(outside, allowed)

        target = allowed / "card.md"
        write_text(target, "x")
        linked_dir = self.root / "linked_ideas"
        os.symlink(allowed, linked_dir)
        with self.assertRaises(ValueError):
            gh.safe_trash_file(target, linked_dir)

        symlink_file = allowed / "link.md"
        os.symlink(target, symlink_file)
        with self.assertRaises(ValueError):
            gh.safe_trash_file(symlink_file, allowed)

        with self.assertRaises(ValueError):
            gh.safe_trash_file(allowed, allowed)

    def test_safe_trash_fallback_moves_into_isolated_root(self):
        allowed = self.db("ideas")
        target = allowed / "old_card.md"
        write_text(target, "archived")
        trash_root = self.root / "trash_root"
        with patch.dict(os.environ, {"RADAR_FORCE_FALLBACK_TRASH": "1"}):
            result = gh.safe_trash_file(target, allowed, fallback_trash_root=trash_root)
        self.assertEqual(result, "fallback_trash")
        self.assertFalse(target.exists())
        moved = list(trash_root.rglob("old_card.md"))
        self.assertEqual(len(moved), 1)
        self.assertEqual(moved[0].read_text(encoding="utf-8"), "archived")


class PatrolScoringTest(SandboxCase):
    def metrics(self, **overrides):
        base = {
            "full_name": "acme/demo",
            "stars": 100,
            "forks": 10,
            "issues_disabled": False,
            "opendigger_missing": False,
            "active_contributors_30d": 2,
            "non_doc_ratio": 0.5,
            "builder_weight_sum": 0.0,
            "valid_issues_prs_30d": 0,
            "technical_fork_ratio": 0.0,
            "proxy_demand_events_30d": 0,
            "star_delta_14d": 0,
            "repo_type": "code_runtime",
        }
        base.update(overrides)
        return base

    def test_four_dimensions_and_org_floor(self):
        result = patrol.compute_repo_score(self.metrics(full_name="anthropics/demo"), REPO_SCORING)
        self.assertEqual(result["breakdown"]["code"], 44.0)
        self.assertEqual(result["breakdown"]["builder"], 50.0)
        self.assertEqual(result["breakdown"]["demand"], 0.0)
        self.assertEqual(result["breakdown"]["momentum"], 0.0)
        self.assertEqual(result["effective_builder_weight"], 2.5)
        self.assertEqual(result["total"], 26.0)
        self.assertEqual(result["route"], "skipped")

    def test_issues_disabled_proxy_demand(self):
        result = patrol.compute_repo_score(
            self.metrics(issues_disabled=True, proxy_demand_events_30d=63, stars=1000, forks=50),
            REPO_SCORING,
        )
        self.assertEqual(result["breakdown"]["demand"], 66.5)

    def test_penalties(self):
        awesome = patrol.compute_repo_score(self.metrics(full_name="acme/awesome-list"), REPO_SCORING)
        self.assertEqual(awesome["breakdown"]["penalty"], 40.0)
        self.assertEqual(awesome["total"], 0.0)

        low_activity = patrol.compute_repo_score(
            self.metrics(stars=5000, active_contributors_30d=1, valid_issues_prs_30d=2), REPO_SCORING
        )
        self.assertEqual(low_activity["breakdown"]["penalty"], 35.0)

    def test_hidden_gem_and_daily_must_read_routing(self):
        gem = patrol.compute_repo_score(
            self.metrics(
                stars=500,
                active_contributors_30d=3,
                builder_weight_sum=3.5,
                valid_issues_prs_30d=5,
                technical_fork_ratio=0.1,
                star_delta_14d=100,
            ),
            REPO_SCORING,
        )
        self.assertEqual(gem["route"], "hidden_gem_queue")

        must = patrol.compute_repo_score(
            self.metrics(active_contributors_30d=10, non_doc_ratio=1.0, builder_weight_sum=5.0,
                         valid_issues_prs_30d=1000, star_delta_14d=100000),
            REPO_SCORING,
        )
        self.assertEqual(must["route"], "daily_must_read")

    def test_reread_gatekeeper_conditions_and_calver_ignore(self):
        should, reasons = patrol.evaluate_reread_gatekeeper({"force_deep_read": True}, {}, REREAD_TRIGGERS)
        self.assertTrue(should)
        self.assertIn("condition_d:force_deep_read", reasons)

        should, reasons = patrol.evaluate_reread_gatekeeper(
            {"snapshot": {"last_tag": "v1.2.0"}}, {"latest_tag": "v2.0.0"}, REREAD_TRIGGERS
        )
        self.assertTrue(should)
        self.assertTrue(any(reason.startswith("condition_a:major_bump") for reason in reasons))

        should, reasons = patrol.evaluate_reread_gatekeeper(
            {"snapshot": {"last_tag": "2025.10.1"}}, {"latest_tag": "2026.11.1"}, REREAD_TRIGGERS
        )
        self.assertFalse(should)

        recent = (datetime.now(timezone.utc) - timedelta(days=20)).strftime("%Y-%m-%d")
        should, reasons = patrol.evaluate_reread_gatekeeper(
            {"snapshot": {"last_read_at": recent, "last_tree_hash": "aaa"}},
            {"tree_hash": "bbb", "non_doc_commits_since_last": 40},
            REREAD_TRIGGERS,
        )
        self.assertTrue(should)
        self.assertTrue(any(reason.startswith("condition_b") for reason in reasons))

        should, reasons = patrol.evaluate_reread_gatekeeper(
            {"snapshot": {"stars": 1000}}, {"stars": 2500}, REREAD_TRIGGERS
        )
        self.assertTrue(should)
        self.assertTrue(any(reason.startswith("condition_c:star_inflection") for reason in reasons))

        should, reasons = patrol.evaluate_reread_gatekeeper(
            {"snapshot": {"stars": 1000}}, {"stars": 1000, "new_sa_builders_count": 2}, REREAD_TRIGGERS
        )
        self.assertTrue(should)
        self.assertTrue(any("new_sa_builders" in reason for reason in reasons))

        should, _ = patrol.evaluate_reread_gatekeeper(
            {"snapshot": {"last_tag": "v1.0.0", "last_read_at": recent, "stars": 100}},
            {"latest_tag": "v1.0.0", "stars": 100},
            REREAD_TRIGGERS,
        )
        self.assertFalse(should)


class RecalibrateTest(SandboxCase):
    def setUp(self):
        super().setUp()
        write_json(self.db("scoring_model.json"), REAL_SCORING)
        write_json(
            self.db("builders_index.json"),
            {"items": {"alice": {"weight_multiplier": 3.0, "core_repos": ["acme/widget"]}}},
        )
        self.item = {
            "full_name": "acme/widget",
            "url": "https://github.com/acme/widget",
            "status": "indexed",
            "repo_score": 35.0,
            "score_breakdown": {"code": 50.0, "builder": 0.0, "demand": 50.0, "momentum": 50.0, "penalty": 0.0},
            "tags": ["a", "b"],
            "one_liner": "demo",
            "card_path": "db/repos/acme__widget.md",
            "snapshot": {},
        }
        write_json(self.db("repos_index.json"), {"updated_at": "2026-11-01", "items": {"acme/widget": self.item}})
        self.card = self.db("repos", "acme__widget.md")
        write_text(
            self.card,
            "# acme/widget\n\n| RepoScore | **35.0**（code 50 · builder 0 · demand 50 · momentum 50 · penalty 0） |\n",
        )

    def patches(self):
        return patch.multiple(patrol, DB_DIR=self.root / "db", ROOT=self.root)

    def test_dry_run_previews_without_writing(self):
        before_index = self.db("repos_index.json").read_bytes()
        before_card = self.card.read_bytes()
        with self.patches(), contextlib.redirect_stdout(io.StringIO()) as out:
            rc = patrol.recalibrate_scores(dry_run=True)
        self.assertEqual(rc, 0)
        self.assertEqual(self.db("repos_index.json").read_bytes(), before_index)
        self.assertEqual(self.card.read_bytes(), before_card)
        self.assertIn("acme/widget", out.getvalue())

    def test_write_back_syncs_index_and_card_header(self):
        with self.patches(), contextlib.redirect_stdout(io.StringIO()):
            rc = patrol.recalibrate_scores(dry_run=False)
        self.assertEqual(rc, 0)
        item = read_json(self.db("repos_index.json"))["items"]["acme/widget"]
        self.assertEqual(item["score_breakdown"]["builder"], 60.0)
        self.assertEqual(item["repo_score"], 53.0)
        card_text = self.card.read_text(encoding="utf-8")
        self.assertIn("**53.0**", card_text)
        self.assertNotIn("**35.0**", card_text)

    def test_repo_filter_limits_scope(self):
        with self.patches(), contextlib.redirect_stdout(io.StringIO()):
            rc = patrol.recalibrate_scores(dry_run=False, repos_filter={"other/repo"})
        self.assertEqual(rc, 0)
        self.assertEqual(read_json(self.db("repos_index.json"))["items"]["acme/widget"]["repo_score"], 35.0)


class ValidateDbV2Test(SandboxCase):
    def setUp(self):
        super().setUp()
        write_json(self.db("scoring_model.json"), REAL_SCORING)
        write_json(self.db("seeds.json"), {"seed_repos": []})
        write_json(self.db("taxonomy.json"), {"domains": {}, "aliases": {}})
        write_json(self.db("repos_index.json"), {"items": {}})
        write_json(self.db("builders_index.json"), {"items": {}})
        write_json(
            self.db("lifecycle_policy.json"),
            {
                "version": "2.0.0",
                "capacity_caps": {},
                "retention_scoring": {},
                "prompt_evolution": {"max_extension_depth": 2},
                "circuit_breakers": {},
            },
        )
        write_json(self.db("tombstones.json"), {"items": {}})

    def patches(self):
        return patch.multiple(
            patrol, DB_DIR=self.root / "db", ROOT=self.root, MEMORY_DIR=self.root / "memory"
        )

    def validate(self, strict=True):
        with self.patches(), contextlib.redirect_stdout(io.StringIO()):
            return patrol.validate_db(strict=strict)

    def test_invalid_tombstone_reason_and_empty_summary_fail(self):
        write_json(
            self.db("tombstones.json"),
            {"items": {"acme/x": {
                "reason": "nonsense",
                "cooldown_until": "2026-12-31",
                "summary_one_line": "",
                "no_distillable_value": True,
            }}},
        )
        self.assertFalse(self.validate(strict=True))

    def test_missing_distill_anchor_blocks_strict_only(self):
        write_json(
            self.db("tombstones.json"),
            {"items": {"acme/x": {
                "reason": "superseded",
                "cooldown_until": "2026-12-31",
                "summary_one_line": "被上位替代",
                "distilled_to": ["db/insights/patterns.md#PAT-999"],
            }}},
        )
        self.assertFalse(self.validate(strict=True))
        self.assertTrue(self.validate(strict=False))

    def test_existing_distill_anchor_passes_strict(self):
        write_text(self.db("insights", "patterns.md"), "### PAT-001 · 去重\n- **标签**：`a` · `b`\n")
        write_json(
            self.db("tombstones.json"),
            {"items": {"acme/x": {
                "reason": "superseded",
                "cooldown_until": "2026-12-31",
                "summary_one_line": "被上位替代",
                "distilled_to": ["db/insights/patterns.md#PAT-001"],
            }}},
        )
        self.assertTrue(self.validate(strict=True))

    def test_private_distill_anchor_with_and_without_ledger(self):
        ledger = self.root / "private" / "decisions_ledger.md"
        write_json(self.db("tombstones.json"), {"items": {"acme/x": {
            "reason": "superseded",
            "cooldown_until": "2099-12-31",
            "summary_one_line": "被上位替代",
            "distilled_to": ["private/decisions_ledger.md#DEC-008"],
        }}})
        stdout = io.StringIO()
        with self.patches(), contextlib.redirect_stdout(stdout):
            self.assertTrue(patrol.validate_db(strict=True))
        self.assertIn("[INFO] 墓碑 acme/x 的本地决策锚点跳过校验", stdout.getvalue())
        write_text(ledger, "### DEC-001 · Unrelated\n")
        self.assertFalse(self.validate(strict=True))
        write_text(ledger, "### DEC-008 · Matching decision\n")
        self.assertTrue(self.validate(strict=True))

    def test_research_frontier_depth_and_status_guard(self):
        write_json(
            self.memory("research_frontier.json"),
            {"extension_branches": [
                {"branch_id": "br-1", "status": "approved", "depth": 3, "budget_repos": 1},
            ]},
        )
        self.assertFalse(self.validate(strict=True))

        write_json(
            self.memory("research_frontier.json"),
            {"extension_branches": [
                {"branch_id": "br-1", "status": "converged", "depth": 2, "budget_repos": 0},
            ]},
        )
        self.assertTrue(self.validate(strict=True))

        write_json(
            self.memory("research_frontier.json"),
            {"extension_branches": [
                {"branch_id": "br-1", "status": "unknown", "depth": 1, "budget_repos": 1},
            ]},
        )
        self.assertFalse(self.validate(strict=True))

    def test_lifecycle_policy_sections_required(self):
        write_json(
            self.db("lifecycle_policy.json"),
            {"version": "2.0.0", "capacity_caps": {}, "retention_scoring": {}, "prompt_evolution": {}},
        )
        self.assertFalse(self.validate(strict=True))


class DashboardDataTest(SandboxCase):
    def setUp(self):
        super().setUp()
        write_json(self.db("scoring_model.json"), REAL_SCORING)
        write_json(self.db("seeds.json"), {"seed_repos": []})
        write_json(self.db("taxonomy.json"), {"domains": {}, "aliases": {}})
        write_json(self.db("repos_index.json"), {"items": {}})
        write_json(self.db("builders_index.json"), {"items": {}})
        write_json(self.db("lifecycle_policy.json"), REAL_POLICY)
        write_json(self.db("tombstones.json"), {"updated_at": "2026-11-30", "items": {}})
        write_text(self.db("insights", "patterns.md"), "### PAT-001 · 去重\n- **标签**：`a` · `b`\n- **核心机制**：按哈希去重。\n")
        write_text(
            self.root / "private" / "decisions_ledger.md",
            "### DEC-001 · 网关选型（2026-11-28）\n- **原 Idea ID**：`idea-20261128-gateway-contracts`\n",
        )

    def test_dashboard_bundles_insights_tombstones_and_decisions(self):
        anchors = [
            "db/insights/patterns.md#PAT-001",
            "private/decisions_ledger.md#DEC-001",
            "db/ideas/20990101-draft.md",
        ]
        tombstones = {"updated_at": "2026-11-30", "items": {"old/repo": {"distilled_to": anchors}}}
        write_json(self.db("tombstones.json"), tombstones)
        with patch.multiple(
            patrol,
            DB_DIR=self.root / "db",
            MEMORY_DIR=self.root / "memory",
            DASHBOARD_DIR=self.root / "dashboard",
            ROOT=self.root,
        ), contextlib.redirect_stdout(io.StringIO()):
            patrol.build_dashboard_data()

        public_text = (self.root / "dashboard" / "data.js").read_text(encoding="utf-8").strip()
        self.assertTrue(public_text.startswith("window.RADAR_DATA = "))
        public_body = public_text[len("window.RADAR_DATA = "):].strip()
        self.assertTrue(public_body.endswith(";"))
        payload = json.loads(public_body[:-1])
        self.assertEqual(payload["insights"]["patterns"][0]["id"], "PAT-001")
        self.assertEqual(payload["tombstones"]["updated_at"], "2026-11-30")
        self.assertEqual(payload["tombstones"]["items"]["old/repo"]["distilled_to"], anchors[:1])
        self.assertNotIn("private/decisions_ledger.md", public_text)
        self.assertNotIn("db/ideas/20990101-draft.md", public_text)
        self.assertEqual(payload["lifecycle_policy_version"], REAL_POLICY["version"])

        private_text = (self.root / "dashboard" / "private_data.js").read_text(encoding="utf-8").strip()
        self.assertTrue(private_text.startswith("window.RADAR_PRIVATE_DATA = "))
        private_body = private_text[len("window.RADAR_PRIVATE_DATA = "):].strip()
        self.assertEqual(json.loads(private_body[:-1])["tombstones"], tombstones)
        self.assertEqual(read_json(self.db("tombstones.json")), tombstones)
        private_payload = json.loads(private_body[:-1])
        self.assertEqual(private_payload["decisions_ledger"][0]["id"], "DEC-001")
        self.assertEqual(private_payload["decisions_ledger"][0]["idea_id"], "idea-20261128-gateway-contracts")


class IdeaRadarTest(SandboxCase):
    def test_worker_mission_priority_keeps_extensions_before_p2_gaps(self):
        write_json(self.db("repos_index.json"), {"items": {
            "acme/force": {"force_deep_read": True},
            "acme/queued": {"status": "hidden_gem_queue"},
        }})
        write_json(self.memory("pending_tasks.json"), {"tasks": [{"full_name": "acme/patrol"}]})
        write_json(self.memory("discovered_candidates.json"), {
            "new_repos_by_sa_builders": [{"full_name": "acme/new"}],
            "co_starred_by_multiple_builders": [{"full_name": "acme/starred"}],
        })
        candidates = []
        for repo, priority, title, stars, score in (
            ("p2-zero", "P2", "P2", 0, 95),
            ("p2-active", "P2", "P2", 10, 60),
            ("branch", "P1", "[延伸分支] approved", 5, 52),
            ("p1", "P1", "P1", 30, 50),
            ("p0", "P0", "P0", 40, 70),
        ):
            candidates.append({
                "full_name": f"acme/{repo}",
                "stars": stars,
                "prelim_score": score,
                "matched_gaps": [{"idea_priority": priority, "idea_title": title}],
            })
        write_json(self.memory("idea_matches.json"), {"gap_candidates": candidates})
        with patch.multiple(radar, DB_DIR=self.root / "db", MEMORY_DIR=self.root / "memory"):
            result = radar.build_worker_missions()
        self.assertEqual(
            [(m["full_name"], m["priority_rank"]) for m in result["missions"]],
            [("acme/force", 0), ("acme/p0", 10), ("acme/p1", 11), ("acme/branch", 12),
             ("acme/p2-active", 14), ("acme/p2-zero", 14), ("acme/patrol", 20),
             ("acme/queued", 30), ("acme/new", 31), ("acme/starred", 32)],
        )

    def test_query_plan_keeps_must_modules_before_should(self):
        matches = {"ideas": [
            {
                "idea_id": "idea-20261128-should",
                "title": "P1 should 想法",
                "priority": "P1",
                "status": "active",
                "coverage_pct": 0,
                "top_matches": [],
                "uncovered_modules": [
                    {"name": "可选模块", "priority": "should", "search_queries": ["should-query"], "tags": []},
                ],
            },
            {
                "idea_id": "idea-20261128-must",
                "title": "P1 must 想法",
                "priority": "P1",
                "status": "active",
                "coverage_pct": 0,
                "top_matches": [],
                "uncovered_modules": [
                    {"name": "必备模块", "priority": "must", "search_queries": ["must-query"], "tags": []},
                ],
            },
        ]}
        frontier = {"extension_branches": [{
            "branch_id": "br-1",
            "status": "approved",
            "depth": 1,
            "budget_repos": 2,
            "repos_consumed": 0,
            "parent_idea_id": "idea-20261128-must",
            "question": "延伸问题",
            "search_queries": ["branch-query"],
        }]}
        policy = {"prompt_evolution": {
            "max_extension_depth": 2, "convergence_coverage_pct": 85.0, "convergence_min_matches": 2,
        }}
        plan = radar.plan_gap_queries(matches, frontier, policy)
        self.assertEqual([entry["query"] for entry in plan], ["must-query", "should-query", "branch-query"])

    def test_status_reports_extension_branch_and_health(self):
        write_json(self.db("seeds.json"), {"seed_repos": [
            {"full_name": "A/B"}, {"full_name": "Old/Repo"}, {"full_name": "old/expired"},
        ]})
        write_json(self.db("repos_index.json"), {"items": {"a/b": {"status": "indexed"}}})
        write_json(self.db("tombstones.json"), {"items": {
            "old/repo": {"cooldown_until": "2099-12-31"},
            "old/expired": {"cooldown_until": "2000-01-01"},
        }})
        write_json(self.db("builders_index.json"), {"items": {}})
        write_json(self.db("ideas", "ideas_index.json"), {"items": {}, "user_focus_themes": []})
        write_json(self.db("lifecycle_policy.json"), REAL_POLICY)
        write_json(self.memory("idea_matches.json"), {"ideas": []})
        write_json(self.memory("worker_missions.json"), {
            "total_missions": 1,
            "counts_by_type": {"P1_extension_branch": 1},
            "p2_paused_for_capacity": True,
        })
        write_json(self.memory("discovered_candidates.json"), {})
        write_json(self.memory("lifecycle_report.json"), {
            "health_summary": {
                "active_repo_cards": 17, "active_repo_cards_max": 40,
                "builders_total": 74, "builders_max": 120,
            },
            "distill_pending": [{"full_name": "a/b"}, {"full_name": "c/d"}],
            "purge_approved": [],
            "brain_trigger_flags": ["purge_candidates_waiting(3)"],
        })
        write_json(self.memory("research_frontier.json"), {
            "cycle_number": 7,
            "circuit_breaker": {"open": True, "reason": "连续门禁失败"},
        })

        with patch.multiple(
            radar,
            DB_DIR=self.root / "db",
            MEMORY_DIR=self.root / "memory",
            IDEAS_INDEX_PATH=self.db("ideas", "ideas_index.json"),
            PRIVATE_DIR=self.root / "private",
        ), contextlib.redirect_stdout(io.StringIO()) as out:
            radar.print_status()
        text = out.getvalue()
        self.assertIn("活跃种子覆盖 1/2（已立碑 1）", text)
        self.assertIn("P1 延伸分支仓   : 1", text)
        self.assertIn("P2 冷门扩张已暂停", text)
        self.assertIn("[v2.0 自治健康度与熔断水位]", text)
        self.assertIn("17 / 40", text)
        self.assertIn("74 / 120", text)
        self.assertIn("已熔断", text)
        self.assertIn("Cycle #7", text)
        self.assertIn("purge_candidates_waiting(3)", text)
        self.assertIn("待提纯淘汰 : 2", text)

    def test_extension_branch_consumption_syncs_indexed_repos(self):
        write_json(self.db("repos_index.json"), {"items": {"a/b": {"status": "indexed"}}})
        write_json(self.memory("research_frontier.json"), {
            "extension_branches": [{
                "branch_id": "br-1",
                "status": "approved",
                "candidate_repos": ["a/b", "c/d"],
                "repos_consumed": 0,
            }],
        })
        with patch.multiple(radar, DB_DIR=self.root / "db", MEMORY_DIR=self.root / "memory"):
            self.assertEqual(radar.sync_extension_branch_consumption(), 1)
            branch = read_json(self.memory("research_frontier.json"))["extension_branches"][0]
            self.assertEqual(branch["repos_consumed"], 1)
            self.assertEqual(branch["consumed_repos"], ["a/b"])
            self.assertEqual(radar.sync_extension_branch_consumption(), 0)


class LifecycleManagerTest(SandboxCase):
    def _seed_policy_and_indexes(self, builders, ideas=None, repos=None, tombstones=None):
        write_json(self.db("lifecycle_policy.json"), REAL_POLICY)
        write_json(self.db("scoring_model.json"), REAL_SCORING)
        write_json(self.db("seeds.json"), {"seed_repos": []})
        write_json(self.db("repos_index.json"), {"updated_at": "2026-11-01", "items": repos or {}})
        write_json(self.db("builders_index.json"), {"updated_at": "2026-11-01", "items": builders})
        write_json(self.db("tombstones.json"), tombstones or {"items": {}})
        if ideas is not None:
            write_json(self.db("ideas", "ideas_index.json"), {"updated_at": "2026-11-01", "items": ideas})

    @contextlib.contextmanager
    def sandbox(self):
        with patch.multiple(
            lifecycle,
            DB_DIR=self.root / "db",
            MEMORY_DIR=self.root / "memory",
            ROOT=self.root,
        ), patch.multiple(
            scan,
            DB_DIR=self.root / "db",
            MEMORY_DIR=self.root / "memory",
            ROOT=self.root,
            IDEAS_DIR=self.root / "db" / "ideas",
            INSIGHTS_DIR=self.root / "db" / "insights",
        ), patch.dict(os.environ, {"RADAR_FORCE_FALLBACK_TRASH": "1"}):
            yield

    def test_demotes_overdue_tier_a_builders(self):
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        self._seed_policy_and_indexes({
            "old_a": {"tier": "A", "manual_lock": False, "core_repos": [], "recent_signals_30d": [],
                      "last_checked_at": "2020-01-01", "weight_multiplier": 1.5},
            "locked_a": {"tier": "A", "manual_lock": True, "core_repos": [], "recent_signals_30d": [],
                         "last_checked_at": "2020-01-01", "weight_multiplier": 1.5},
            "fresh_a": {"tier": "A", "manual_lock": False, "core_repos": [], "recent_signals_30d": [],
                        "last_checked_at": today, "weight_multiplier": 1.5},
        })
        with self.sandbox(), contextlib.redirect_stdout(io.StringIO()):
            rc = lifecycle.run_apply_approved()
        self.assertEqual(rc, 0)
        builders = read_json(self.db("builders_index.json"))["items"]
        self.assertEqual(builders["old_a"]["tier"], "B")
        self.assertEqual(builders["old_a"]["weight_multiplier"], 0.8)
        self.assertEqual(builders["locked_a"]["tier"], "A")
        self.assertEqual(builders["locked_a"]["weight_multiplier"], 1.5)
        self.assertEqual(builders["fresh_a"]["tier"], "A")

    def test_purges_only_overdue_archived_idea_cards(self):
        old_card = "db/ideas/20200101_old.md"
        syn_card = "db/ideas/20200102_synthesized.md"
        active_card = "db/ideas/20200103_active.md"
        for rel in (old_card, syn_card, active_card):
            write_text(self.root / rel, "idea card\n")
        self._seed_policy_and_indexes(
            builders={},
            ideas={
                "idea-20200101-old": {"id": "idea-20200101-old", "title": "old", "status": "archived",
                                      "updated_at": "2020-01-01", "card_path": old_card},
                "idea-20200102-synthesized": {"id": "idea-20200102-synthesized", "title": "syn",
                                              "status": "synthesized", "updated_at": "2020-01-02",
                                              "card_path": syn_card},
                "idea-20200103-active": {"id": "idea-20200103-active", "title": "act", "status": "active",
                                         "updated_at": "2020-01-03", "card_path": active_card},
            },
        )
        with self.sandbox(), contextlib.redirect_stdout(io.StringIO()):
            rc = lifecycle.run_apply_approved()
        self.assertEqual(rc, 0)
        self.assertFalse((self.root / old_card).exists())
        self.assertTrue((self.root / syn_card).exists())
        self.assertTrue((self.root / active_card).exists())
        ideas = read_json(self.db("ideas", "ideas_index.json"))["items"]
        self.assertNotIn("idea-20200101-old", ideas)
        self.assertIn("idea-20200102-synthesized", ideas)
        self.assertIn("idea-20200103-active", ideas)
        moved = list((self.root / "memory" / ".trash").rglob("20200101_old.md"))
        self.assertEqual(len(moved), 1)

    def test_purge_gate_blocks_without_tombstone(self):
        card = "db/repos/acme__x.md"
        write_text(self.root / card, "card\n")
        repos = {"acme/x": {
            "full_name": "acme/x",
            "url": "https://github.com/acme/x",
            "status": "indexed",
            "repo_score": 10.0,
            "score_breakdown": {"code": 0, "builder": 0, "demand": 0, "momentum": 0, "penalty": 0},
            "tags": ["a", "b"],
            "one_liner": "x",
            "card_path": card,
            "snapshot": {},
            "lifecycle_state": "purge_approved",
        }}
        self._seed_policy_and_indexes(builders={}, repos=repos)
        with self.sandbox(), contextlib.redirect_stdout(io.StringIO()):
            rc = lifecycle.run_apply_approved()
        self.assertEqual(rc, 1)
        self.assertTrue((self.root / card).exists())
        self.assertIn("acme/x", read_json(self.db("repos_index.json"))["items"])


class PromptCompilerSortTest(SandboxCase):
    def test_closed_branch_with_verdict_survives_compilation_without_worker_requeue(self):
        frontier_path = self.memory("research_frontier.json")
        write_json(self.db("lifecycle_policy.json"), {"capacity_caps": {"frontier_active_branches_max": 1}})
        write_json(frontier_path, {"cycle_number": 3, "extension_branches": [
            {"branch_id": "active-branch", "status": "approved", "budget_repos": 2},
            {"branch_id": "just-closed-branch", "status": "approved", "budget_repos": 2, "repos_consumed": 2},
            {"branch_id": "old-closed-branch", "status": "pruned", "closed_at": "2000-01-01"},
        ]})
        with patch.multiple(
            compiler,
            DB_DIR=self.root / "db",
            MEMORY_DIR=self.root / "memory",
            FRONTIER_PATH=frontier_path,
            RUNTIME_DIR=self.root / "prompts" / "runtime",
        ), contextlib.redirect_stdout(io.StringIO()):
            compiler.compile_all()
            frontier = read_json(frontier_path)
            active, closed = frontier["extension_branches"]
            self.assertEqual(active["branch_id"], "active-branch")
            self.assertEqual((closed["branch_id"], closed["status"], closed["repos_consumed"]),
                             ("just-closed-branch", "converged", 2))
            self.assertEqual(closed["close_reason"], "budget_exhausted")
            worker = self.root / "prompts" / "runtime" / "worker_next_run.md"
            brain = self.root / "prompts" / "runtime" / "brain_next_run.md"
            self.assertIn("active-branch", worker.read_text(encoding="utf-8"))
            self.assertNotIn("just-closed-branch", worker.read_text(encoding="utf-8"))
            self.assertIn("just-closed-branch", brain.read_text(encoding="utf-8"))
            closed["conclusion"] = "Recorded verdict"
            write_json(frontier_path, frontier)
            compiler.compile_all()
            self.assertEqual(read_json(frontier_path)["extension_branches"][1], closed)
            self.assertNotIn("just-closed-branch", brain.read_text(encoding="utf-8"))

    def test_key_discoveries_undistilled_first_and_newest_first(self):
        frontier_path = self.memory("research_frontier.json")
        write_json(frontier_path, {
            "cycle_number": 1,
            "key_discoveries": [
                {"title": "d1", "distilled": True, "observed_at": "2026-11-25"},
                {"title": "d2", "distilled": False, "observed_at": "2026-11-20"},
                {"title": "d3", "distilled": False, "observed_at": "2026-11-27"},
                {"title": "d4", "distilled": True, "observed_at": "2026-11-28"},
            ],
            "recently_researched": [],
            "extension_branches": [],
        })
        with patch.multiple(
            compiler,
            DB_DIR=self.root / "db",
            MEMORY_DIR=self.root / "memory",
            FRONTIER_PATH=frontier_path,
        ):
            compiler.init_or_sync_frontier()
        titles = [d["title"] for d in read_json(frontier_path)["key_discoveries"]]
        self.assertEqual(titles, ["d3", "d2", "d4", "d1"])

    def test_compile_all_writes_runtime_prompts(self):
        frontier_path = self.memory("research_frontier.json")
        write_json(frontier_path, {"cycle_number": 3, "circuit_breaker": {"open": False}})
        with patch.multiple(
            compiler,
            DB_DIR=self.root / "db",
            MEMORY_DIR=self.root / "memory",
            FRONTIER_PATH=frontier_path,
            RUNTIME_DIR=self.root / "prompts" / "runtime",
            TEMPLATES_DIR=self.root / "prompts" / "templates",
        ), contextlib.redirect_stdout(io.StringIO()):
            compiler.compile_all()
        for name in ("worker_next_run.md", "brain_next_run.md", "architect_audit_packet.md"):
            path = self.root / "prompts" / "runtime" / name
            self.assertTrue(path.exists(), name)
            self.assertNotIn("GENERATED_AT", path.read_text(encoding="utf-8"), name)


class CycleOrchestratorOrderTest(SandboxCase):
    def setUp(self):
        super().setUp()
        write_json(self.db("lifecycle_policy.json"), REAL_POLICY)
        write_json(self.memory("research_frontier.json"), {
            "cycle_number": 1,
            "circuit_breaker": {"open": False, "consecutive_strict_failures": 0, "reason": ""},
            "daily_worker_reads": {"date": datetime.now(timezone.utc).date().isoformat(), "count": 0},
        })

    def patches(self):
        return patch.multiple(
            cycle,
            DB_DIR=self.root / "db",
            MEMORY_DIR=self.root / "memory",
            FRONTIER_PATH=self.memory("research_frontier.json"),
        )

    def test_daily_engine_updates_state_then_scans_then_compiles_then_dashboard(self):
        calls = []
        cycle_snapshot = {}
        frontier_path = self.memory("research_frontier.json")

        def fake_run_step(title, script_name, extra_args, allow_fail=False):
            calls.append((script_name, tuple(extra_args)))
            if script_name == "lifecycle_scan.py":
                cycle_snapshot["cycle_number"] = read_json(frontier_path)["cycle_number"]
            return 0

        with self.patches(), patch.object(cycle, "run_step", side_effect=fake_run_step), \
                contextlib.redirect_stdout(io.StringIO()):
            rc = cycle.mode_daily_engine(skip_network=True, exec_worker_cmd=None)

        self.assertEqual(rc, 0)
        validate_i = calls.index(("patrol_gatekeeper.py", ("--sync-signals", "--validate", "--strict")))
        scan_i = calls.index(("lifecycle_scan.py", ("--scan",)))
        compile_i = calls.index(("prompt_compiler.py", ("--compile",)))
        dashboard_i = calls.index(("patrol_gatekeeper.py", ("--build-dashboard",)))
        self.assertLess(validate_i, scan_i)
        self.assertLess(scan_i, compile_i)
        self.assertLess(compile_i, dashboard_i)
        self.assertEqual(calls[0], ("lifecycle_manager.py", ("--gc-runtime",)))
        self.assertNotIn(("lifecycle_manager.py", ("--scan",)), calls)
        self.assertEqual(cycle_snapshot["cycle_number"], 2)

        log_lines = (self.memory("run_log.jsonl")).read_text(encoding="utf-8").strip().splitlines()
        record = json.loads(log_lines[-1])
        self.assertEqual(record["mode"], "daily_engine")
        self.assertTrue(record["run_id"].startswith("daily-engine-"))
        self.assertEqual(record["strict_validation"], "passed")
        self.assertEqual(record["patrol_status"], "skipped_no_network")

    def test_post_brain_scans_before_compiling_and_dashboards_last(self):
        calls = []

        def fake_run_step(title, script_name, extra_args, allow_fail=False):
            calls.append((script_name, tuple(extra_args)))
            return 0

        with self.patches(), patch.object(cycle, "run_step", side_effect=fake_run_step), \
                contextlib.redirect_stdout(io.StringIO()):
            rc = cycle.mode_post_brain(clean_legacy_prompts=False)

        self.assertEqual(rc, 0)
        self.assertEqual(calls[0], ("lifecycle_manager.py", ("--gc-runtime", "--apply-approved")))
        validate_i = calls.index(("patrol_gatekeeper.py", ("--sync-signals", "--validate", "--strict")))
        scan_i = calls.index(("lifecycle_scan.py", ("--scan",)))
        compile_i = calls.index(("prompt_compiler.py", ("--compile",)))
        dashboard_i = calls.index(("patrol_gatekeeper.py", ("--build-dashboard",)))
        export_i = calls.index(("export_public_repo.py", ()))
        self.assertLess(validate_i, scan_i)
        self.assertLess(scan_i, compile_i)
        self.assertLess(compile_i, dashboard_i)
        self.assertLess(dashboard_i, export_i)
        self.assertEqual(calls[-2:], [
            ("patrol_gatekeeper.py", ("--build-dashboard",)),
            ("export_public_repo.py", ()),
        ])

        frontier = read_json(self.memory("research_frontier.json"))
        self.assertEqual(frontier["cycle_number"], 2)
        self.assertTrue(frontier.get("last_brain_maintenance_at"))


class StaticSafetyTest(unittest.TestCase):
    def test_scripts_have_no_permanent_delete_api(self):
        forbidden = (".unlink(", "os.unlink(", "os.remove(", "shutil.rmtree(")
        offenders = {}
        for path in sorted((REPO_ROOT / "scripts").glob("*.py")):
            text = path.read_text(encoding="utf-8")
            hits = [token for token in forbidden if token in text]
            if hits:
                offenders[path.name] = hits
        self.assertEqual(offenders, {})


if __name__ == "__main__":
    unittest.main()
