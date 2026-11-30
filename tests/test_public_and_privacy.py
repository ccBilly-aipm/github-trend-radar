"""公开导出 v2 与公私边界硬审计的回归测试（仅标准库）。"""

import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
EXPORT_SCRIPT = SCRIPTS / "export_public_repo.py"
AUDIT_SCRIPT = SCRIPTS / "privacy_audit.py"
WORKFLOWS = ROOT / ".github" / "workflows"

FULL_GITIGNORE = """\
private/
db/ideas/*
!db/ideas/_template.md
!db/ideas/_schema.json
dashboard/private_data.js
prompts/runtime/
prompts/dev/
memory/etag_cache.json
memory/idea_matches.json
memory/worker_missions.json
memory/research_frontier.json
memory/lifecycle_report.json
memory/.radar.lock
memory/.trash/
ops/launchd/*.local.plist
.env
.DS_Store
__pycache__/
*.pyc
"""


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, payload) -> None:
    write_text(path, json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def run_script(script: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script)] + list(args),
        capture_output=True,
        text=True,
        check=False,
    )


def run_audit(root: Path, *args: str) -> subprocess.CompletedProcess:
    return run_script(AUDIT_SCRIPT, "--root", str(root), *args)


class TempDirTestCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)


# ---------------------------------------------------------------------------
# 导出 v2
# ---------------------------------------------------------------------------

PATTERNS_MD = """\
# 可复用架构原语库（V1）

## 条目模板

```markdown
### PAT-001 · <模板示例>
- **标签**：`template-tag`
- **证据来源**：`template/repo`
- **核心机制**：这是模板占位，不应被当成真实条目导出。
```

---

## 已提纯模式清单

### PAT-101 · 幂等重试闸门
- **标签**：`idempotency` · `retry`
- **首次提炼 / 最近验证**：2026-01-01 / 2026-02-01
- **证据来源**：`acme/widget`（src/retry.py 的幂等键实现）
- **核心机制**：用业务幂等键 + 指数退避把重试收敛为一次可观察的状态迁移。
- **适用场景**：任何需要跨进程重试的写路径。
- **工程代价与边界**：需要维护幂等键存储并设置容量上限。
"""

ANTI_PATTERNS_MD = """\
# 真实高频痛点与反模式库（V2）

## 条目模板

```markdown
### ANTI-001 · <模板示例>
- **标签**：`template-tag`
- **真实失效表现**：模板占位，不应被导出。
```

---

## 已验证反模式清单

### ANTI-201 · 无界缓存
- **标签**：`cache` · `memory`
- **证据来源**：`acme/cachefail`（Issue #42）
- **常见错误假设**：缓存命中率高就不需要淘汰。
- **真实失效表现**：进程内存随缓存条目线性增长直至 OOM。
- **正确规避做法**：强制容量上限 + TTL。
"""

TREND_SHIFTS_MD = """\
# 跨仓范式拐点时间线（V4）

## 条目模板

```markdown
### SHIFT-001 · <模板示例>
- **涉及标签**：`template-tag`
- **拐点观察**：模板占位，不应被导出。
```

---

## 范式演进记录

### SHIFT-301 · 单体 → 可组合 Agent 运行时（2026-03）
- **涉及标签**：`agent-runtime`
- **印证项目 / 人物**：`acme/alpha`、`acme/beta`；`@alice`
- **拐点观察**：生态投入从单体 Agent 框架迁移到可组合运行时与工具协议。
- **FDE 行动含义**：默认假设从「选框架」改为「选协议与运行时边界」。
"""


def make_export_fixture(root: Path) -> None:
    insights = root / "db" / "insights"
    write_text(insights / "patterns.md", PATTERNS_MD)
    write_text(insights / "anti_patterns.md", ANTI_PATTERNS_MD)
    write_text(insights / "trend_shifts.md", TREND_SHIFTS_MD)
    write_json(
        root / "db" / "tombstones.json",
        {
            "_schema": {
                "version": "1.0.0",
                "item_fields": {
                    "distilled_to": ["如 db/insights/patterns.md#PAT-001 或 private/decisions_ledger.md#DEC-001"],
                },
            },
            "items": {
                "old/demo": {
                    "purged_at": "2026-01-01",
                    "reason": "superseded",
                    "superseded_by": "acme/widget",
                    "distilled_to": [
                        "db/insights/patterns.md#PAT-101",
                        "private/decisions_ledger.md#DEC-007",
                    ],
                    "summary_one_line": "被 acme/widget 完全覆盖的旧重试轮子",
                    "reopen_if": ["major_v2_rewrite"],
                    "cooldown_until": "2099-12-31",
                },
                "old/private-only": {
                    "reason": "brain_kill_list",
                    "distilled_to": [
                        "private/decisions_ledger.md#DEC-008",
                        "db/ideas/20261128-demo.md#IDEA-1",
                    ],
                    "summary_one_line": "无可公开迁移价值",
                    "reopen_if": [],
                    "cooldown_until": "2099-12-31",
                },
            },
        },
    )
    write_json(root / "db" / "lifecycle_policy.json", {"version": "2.0.0"})
    write_json(
        root / "db" / "scoring_model.json",
        {
            "version": "1.2.0",
            "repo_scoring": {"weights": {"code_activity": 0.25, "builder_endorsement": 0.30}},
            "builder_weighting": {"trend_cluster": {"window_days": 30, "min_unique_builder_weight_sum": 6.0}},
        },
    )
    write_json(
        root / "db" / "repos_index.json",
        {
            "items": {
                "acme/widget": {
                    "full_name": "acme/widget",
                    "url": "https://github.com/acme/widget",
                    "status": "indexed",
                    "repo_type": "code_runtime",
                    "repo_score": 88.5,
                    "tags": ["retry", "reliability"],
                    "one_liner": "幂等重试闸门示范仓。",
                    "snapshot": {"stars": 1234, "last_tag": "v1.0.0", "last_read_at": "2026-11-30"},
                },
                "acme/skipped": {
                    "full_name": "acme/skipped",
                    "status": "skipped",
                    "repo_score": 1.0,
                },
            }
        },
    )
    write_json(
        root / "db" / "builders_index.json",
        {
            "items": {
                "alice": {
                    "login": "alice",
                    "name": "Alice",
                    "url": "https://github.com/alice",
                    "tier": "S",
                    "weight_multiplier": 3.0,
                    "core_repos": ["acme/alpha"],
                    "recent_signals_30d": [
                        {"observed_at": "2026-11-30", "tags": ["agent-runtime", "tool-calling"]}
                    ],
                },
                "bob": {
                    "login": "bob",
                    "tier": "B",
                    "weight_multiplier": 1.0,
                },
            }
        },
    )


class ExportPublicRepoTest(TempDirTestCase):
    def test_export_v2_schema_insights_and_tombstones(self):
        make_export_fixture(self.root)
        proc = run_script(EXPORT_SCRIPT, "--root", str(self.root))
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        self.assertTrue((self.root / "public_trends.json").exists())
        self.assertTrue((self.root / "llms.txt").exists())
        for name in ("public_trends.json", "llms.txt"):
            self.assertEqual(stat.S_IMODE((self.root / name).stat().st_mode), 0o644)

        payload = json.loads((self.root / "public_trends.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["schema"], "github-trend-radar-public/v2.0")
        self.assertEqual(payload["lifecycle_policy_version"], "2.0.0")
        self.assertEqual(payload["scoring_version"], "1.2.0")
        self.assertEqual(payload["indexed_repos_count"], 1)
        self.assertEqual(payload["top_repos"][0]["full_name"], "acme/widget")
        self.assertEqual(payload["key_builders"][0]["login"], "alice")

        summary = payload["insights_summary"]
        self.assertEqual(summary["counts"], {"patterns": 1, "anti_patterns": 1, "trend_shifts": 1})
        pattern = summary["patterns"][0]
        self.assertEqual(pattern["id"], "PAT-101")
        self.assertEqual(pattern["anchor"], "db/insights/patterns.md#PAT-101")
        self.assertIn("幂等重试闸门", pattern["title"])
        self.assertIn("idempotency", pattern["tags"])
        self.assertIn("retry", pattern["tags"])
        self.assertIn("acme/widget", pattern["sources"])
        self.assertIn("幂等键", pattern["summary"])
        self.assertEqual(summary["anti_patterns"][0]["id"], "ANTI-201")
        self.assertEqual(summary["trend_shifts"][0]["id"], "SHIFT-301")

        tombstones = payload["tombstones_summary"]
        self.assertEqual(tombstones["count"], 2)
        by_name = {item["full_name"]: item for item in tombstones["items"]}
        self.assertEqual(
            by_name["old/demo"]["distilled_to"],
            ["db/insights/patterns.md#PAT-101"],
        )
        self.assertEqual(by_name["old/private-only"]["distilled_to"], [])
        self.assertEqual(by_name["old/demo"]["cooldown_until"], "2099-12-31")

        serialized = json.dumps(payload, ensure_ascii=False)
        self.assertNotIn("private/", serialized)
        self.assertNotIn("db/ideas/", serialized)
        self.assertNotIn("PAT-001", serialized)

        llms = (self.root / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("## Distilled Engineering Insights (V1 / V2 / V4)", llms)
        self.assertIn("## Purged / Tombstoned Repositories", llms)
        self.assertIn("PAT-101", llms)
        self.assertIn("ANTI-201", llms)
        self.assertIn("SHIFT-301", llms)
        self.assertIn("old/demo", llms)
        self.assertNotIn("private/decisions_ledger", llms)
        self.assertNotIn("PAT-001", llms)

    def test_dry_run_writes_nothing(self):
        make_export_fixture(self.root)
        proc = run_script(EXPORT_SCRIPT, "--root", str(self.root), "--dry-run")
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        self.assertIn("[DRY-RUN]", proc.stdout)
        self.assertFalse((self.root / "public_trends.json").exists())
        self.assertFalse((self.root / "llms.txt").exists())

    def test_empty_insights_placeholder(self):
        write_json(self.root / "db" / "repos_index.json", {"items": {}})
        write_json(self.root / "db" / "builders_index.json", {"items": {}})
        write_json(self.root / "db" / "tombstones.json", {"items": {}})
        proc = run_script(EXPORT_SCRIPT, "--root", str(self.root))
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        llms = (self.root / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("## Distilled Engineering Insights (V1 / V2 / V4)", llms)
        self.assertIn("No distilled insights yet", llms)
        self.assertIn("No tombstones yet", llms)


# ---------------------------------------------------------------------------
# privacy_audit.py
# ---------------------------------------------------------------------------

def make_public_repo(root: Path, gitignore: str = FULL_GITIGNORE) -> None:
    write_text(root / ".gitignore", gitignore)
    write_text(root / "README.md", "# Demo Radar\n\nPublic project documentation.\n")
    write_text(root / "AGENTS.md", "# Agents\n\nPublic agent entry.\n")
    write_json(root / "public_trends.json", {"schema": "demo", "top_repos": []})
    write_text(root / "llms.txt", "# Radar llms\n\n- public endpoint\n")
    write_text(root / "dashboard" / "data.js", "window.RADAR_DATA = {};\n")
    write_text(root / "dashboard" / "index.html", "<!doctype html><title>demo</title>\n")
    write_text(root / "db" / "insights" / "patterns.md", "# Patterns\n\n## 已提纯模式清单\n")
    write_text(
        root / "db" / "insights" / "README.md",
        "# Insights\n\n> **隐私铁律**：严禁将个人决策写入 `private/decisions_ledger.md`！\n",
    )
    write_json(
        root / "db" / "tombstones.json",
        {
            "_schema": {
                "item_fields": {
                    "distilled_to": ["如 db/insights/patterns.md#PAT-001 或 private/decisions_ledger.md#DEC-001"]
                }
            },
            "items": {},
        },
    )
    write_text(root / "db" / "repos" / "demo.md", "# demo\n\nPublic repo card.\n")
    write_json(root / "db" / "repos_index.json", {"items": {}})
    write_json(root / "db" / "builders_index.json", {"items": {}})
    write_text(root / "private" / "secret.md", "private-only material\n")
    write_text(root / "memory" / "etag_cache.json", "{}\n")


class PrivacyAuditTest(TempDirTestCase):
    def test_clean_public_repo_passes(self):
        make_public_repo(self.root)
        proc = run_audit(self.root, "--check-gitignore", "--check-git", "--check-files")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("[OK]", proc.stdout)
        self.assertIn("尚未初始化 Git 仓库", proc.stdout)
        self.assertNotIn("[FAIL]", proc.stdout)

    def test_json_report_shape(self):
        make_public_repo(self.root)
        proc = run_audit(self.root, "--check-gitignore", "--check-git", "--check-files", "--json")
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["ok"])
        self.assertIsInstance(payload["errors"], list)
        self.assertIsInstance(payload["warnings"], list)
        self.assertGreater(payload["checked_files_count"], 0)

    def test_missing_gitignore_rule_fails(self):
        broken = FULL_GITIGNORE.replace("memory/.radar.lock\n", "")
        make_public_repo(self.root, gitignore=broken)
        proc = run_audit(self.root, "--check-gitignore")
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn("memory/.radar.lock", proc.stdout)

    def test_secret_token_in_public_file_fails(self):
        make_public_repo(self.root)
        write_text(self.root / "llms.txt", "# Radar\n\ntoken = ghp_ABCDEFGHIJKLMNOPQRSTUVWX\n")
        proc = run_audit(self.root, "--check-files")
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn("疑似凭据泄露", proc.stdout)
        self.assertNotIn("ghp_ABCDEFGHIJKLMNOPQRSTUVWX", proc.stdout)

    def test_home_path_in_public_data_asset_fails(self):
        make_public_repo(self.root)
        write_json(
            self.root / "public_trends.json",
            {"schema": "demo", "leak": "/Users/alice/projects/github-trend-radar"},
        )
        proc = run_audit(self.root, "--check-files")
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn("公开数据资产包含本机绝对家目录路径", proc.stdout)

    def test_private_reference_in_public_card_fails(self):
        make_public_repo(self.root)
        write_text(
            self.root / "db" / "repos" / "acme__leaky.md",
            "# leaky\n\nSee private/decisions_ledger.md#DEC-001 for the decision.\n",
        )
        proc = run_audit(self.root, "--check-files")
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn("公开数据资产引用私有路径", proc.stdout)

    def test_home_path_in_docs_warns_then_strict_fails(self):
        make_public_repo(self.root)
        write_text(self.root / "README.md", "# Demo\n\nRun in /Users/alice/demo/radar.\n")
        normal = run_audit(self.root, "--check-files")
        self.assertEqual(normal.returncode, 0, normal.stdout)
        self.assertIn("[WARN]", normal.stdout)
        strict = run_audit(self.root, "--check-files", "--strict")
        self.assertEqual(strict.returncode, 1, strict.stdout)

    def test_blocklist_hit_is_masked_and_fails(self):
        make_public_repo(self.root)
        write_text(self.root / "private" / "privacy_blocklist.txt", "PROJECT_INTERNAL_CODENAME\n")
        write_text(
            self.root / "dashboard" / "data.js",
            "window.RADAR_DATA = {note: 'PROJECT_INTERNAL_CODENAME'};\n",
        )
        proc = run_audit(self.root, "--check-files")
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn("命中私有敏感词黑名单", proc.stdout)
        self.assertNotIn("PROJECT_INTERNAL_CODENAME", proc.stdout)

    @unittest.skipIf(shutil.which("git") is None, "git binary is required")
    def test_force_added_private_file_is_caught(self):
        make_public_repo(self.root)
        init = subprocess.run(["git", "init", "-q", str(self.root)], capture_output=True, text=True)
        self.assertEqual(init.returncode, 0, init.stderr)
        add = subprocess.run(
            ["git", "-C", str(self.root), "add", "-f", "private/secret.md"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(add.returncode, 0, add.stderr)
        proc = run_audit(self.root, "--check-git")
        self.assertEqual(proc.returncode, 1, proc.stdout)
        self.assertIn("私有文件已被 Git 跟踪", proc.stdout)

    @unittest.skipIf(shutil.which("git") is None, "git binary is required")
    def test_install_hook_writes_executable_pre_commit(self):
        make_public_repo(self.root)
        init = subprocess.run(["git", "init", "-q", str(self.root)], capture_output=True, text=True)
        self.assertEqual(init.returncode, 0, init.stderr)
        proc = run_audit(self.root, "--install-hook")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        hook = self.root / ".git" / "hooks" / "pre-commit"
        self.assertTrue(hook.exists())
        self.assertTrue(os.access(str(hook), os.X_OK))
        body = hook.read_text(encoding="utf-8")
        self.assertIn("privacy_audit.py --check-gitignore --check-git --check-files", body)

    def test_install_hook_without_git_repo_is_graceful(self):
        make_public_repo(self.root)
        proc = run_audit(self.root, "--install-hook")
        self.assertEqual(proc.returncode, 0, proc.stdout)
        self.assertIn("git init", proc.stdout)
        self.assertIn("[INFO]", proc.stdout)


# ---------------------------------------------------------------------------
# 工作流与静态约束
# ---------------------------------------------------------------------------

class WorkflowIntegrityTest(unittest.TestCase):
    def _read(self, name: str) -> str:
        path = WORKFLOWS / name
        self.assertTrue(path.exists(), "%s 不存在" % path)
        return path.read_text(encoding="utf-8")

    def test_ci_validate_workflow(self):
        text = self._read("ci-validate.yml")
        for needle in (
            "actions/checkout@v4",
            "actions/setup-python@v5",
            'python-version: "3.11"',
            "ubuntu-latest",
            "python3 -m unittest discover -s tests -v",
            "python3 scripts/patrol_gatekeeper.py --validate --strict",
            "python3 scripts/privacy_audit.py --check-gitignore --check-git --check-files",
            "workflow_dispatch",
        ):
            self.assertIn(needle, text)
        self.assertIn("pull_request", text)
        self.assertIn("push", text)

    def test_daily_public_refresh_workflow(self):
        text = self._read("daily-public-refresh.yml")
        for needle in (
            "30 1 * * *",
            "workflow_dispatch",
            "contents: write",
            "pages: write",
            "id-token: write",
            "GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}",
            "python3 scripts/patrol_gatekeeper.py --patrol",
            "--sync-signals --validate --strict --build-dashboard",
            "python3 scripts/export_public_repo.py",
            "python3 scripts/privacy_audit.py --check-gitignore --check-git --check-files",
            "[skip ci]",
            "actions/upload-pages-artifact@v3",
            "actions/deploy-pages@v4",
            "ENABLE_GITHUB_PAGES",
            "cp dashboard/index.html _site/index.html",
            "cp dashboard/data.js _site/data.js",
            "cp llms.txt _site/llms.txt",
            "cp public_trends.json _site/public_trends.json",
        ):
            self.assertIn(needle, text)
        copy_lines = [line for line in text.splitlines() if line.strip().startswith("cp ")]
        self.assertTrue(copy_lines)
        for line in copy_lines:
            self.assertNotIn("private_data.js", line, "Pages 打包严禁包含 dashboard/private_data.js")

    def test_scripts_have_no_permanent_delete_api(self):
        forbidden = (".unlink(", "os.remove(", "shutil.rmtree(")
        for script in (EXPORT_SCRIPT, AUDIT_SCRIPT):
            text = script.read_text(encoding="utf-8")
            for token in forbidden:
                self.assertNotIn(token, text, "%s 中出现了永久删除 API: %s" % (script.name, token))

    def test_export_uses_atomic_write_primitives(self):
        self.assertIn("from github_api import atomic_write_text as _atomic_write_text",
                      EXPORT_SCRIPT.read_text(encoding="utf-8"))
        text = (SCRIPTS / "github_api.py").read_text(encoding="utf-8")
        for needle in ("TemporaryDirectory", "NamedTemporaryFile", "os.fsync", "os.replace"):
            self.assertIn(needle, text)


if __name__ == "__main__":
    unittest.main()
