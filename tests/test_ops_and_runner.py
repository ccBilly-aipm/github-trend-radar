"""ops/launchd 运维脚本与多 CLI Worker 适配器的回归测试。

全部用例都在 tempfile 沙箱中读写，绝不触碰宿主机真实 ~/Library/LaunchAgents、
仓库真实 db/ 或 memory/；也不执行任何真实 launchctl bootstrap/bootout。
"""

import json
import os
import plistlib
import shlex
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
RUNNER = REPO_ROOT / "scripts" / "worker_runner.py"
MANAGE = REPO_ROOT / "ops" / "launchd" / "manage_launchd.sh"
LABEL = "com.billy.github-trend-radar.daily"
TODAY_UTC = datetime.now(timezone.utc).date().isoformat()

PROMPT_OK = "# Worker Next Run\n\n> **[READY]** 熔断器关闭，今日剩余预算 `15/15` 仓。\n\n请执行本轮任务。\n"


def default_policy(cap=15, batch=5):
    return {
        "prompt_evolution": {"worker_daily_repo_cap": cap, "worker_batch_size": batch},
        "circuit_breakers": {"lock_stale_minutes": 45},
    }


def default_frontier(open_breaker=False, date="2020-01-01", count=0):
    return {
        "circuit_breaker": {"open": open_breaker, "consecutive_strict_failures": 0, "reason": ""},
        "daily_worker_reads": {"date": date, "count": count},
    }


def default_missions(items=None):
    if items is None:
        items = [{"full_name": "existing/repo", "mission_type": "P1_seed_patrol"}]
    return {"total_missions": len(items), "missions": items}


def default_repos():
    return {"items": {"existing/repo": {"full_name": "existing/repo", "snapshot": {"last_read_at": "2026-01-01"}}}}


def shutil_which(name):
    for directory in os.environ.get("PATH", "").split(os.pathsep):
        candidate = Path(directory) / name
        if candidate.is_file() and os.access(str(candidate), os.X_OK):
            return str(candidate)
    return None


def argv_from(stdout):
    for line in stdout.splitlines():
        if line.startswith("argv: "):
            return json.loads(line[len("argv: "):])
    return None


class WorkerRunnerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name).resolve()
        self.root = (self.tmp / "repo").resolve()
        for sub in ("prompts/runtime", "db", "memory", "scripts"):
            (self.root / sub).mkdir(parents=True, exist_ok=True)
        self.write("prompts/runtime/worker_next_run.md", PROMPT_OK)
        self.write_json("db/lifecycle_policy.json", default_policy())
        self.write_json("db/repos_index.json", default_repos())
        self.write_json("memory/research_frontier.json", default_frontier())
        self.write_json("memory/worker_missions.json", default_missions())

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def write_json(self, rel, data):
        return self.write(rel, json.dumps(data, ensure_ascii=False, indent=2))

    def run_runner(self, *args, root=None, timeout=90):
        cmd = [sys.executable, str(RUNNER), "--root", str(root or self.root)] + list(args)
        return subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True, timeout=timeout)

    def sentinel_template(self, name="sentinel.txt"):
        target = self.tmp / name
        code = "import pathlib; pathlib.Path(%r).write_text('called', encoding='utf-8')" % str(target)
        return f"{sys.executable} -c {shlex.quote(code)}"

    def assert_child_not_called(self, name="sentinel.txt"):
        self.assertFalse((self.tmp / name).exists(), "0-Token 预检失败时不应启动子进程")
        self.assertFalse((self.root / "ops").exists(), "0-Token 预检失败时不应写运行日志")

    # ---------- 0-Token 预检 ----------

    def test_circuit_breaker_open_skips_without_child(self):
        self.write_json("memory/research_frontier.json", default_frontier(open_breaker=True))
        result = self.run_runner("--cmd-template", self.sentinel_template())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("熔断器", result.stdout)
        self.assert_child_not_called()

    def test_banner_skip_markers(self):
        for marker in ("[CIRCUIT BREAKER OPEN]", "[DAILY CAP REACHED]", "[QUEUE EMPTY]"):
            with self.subTest(marker=marker):
                self.write("prompts/runtime/worker_next_run.md", f"# Worker\n\n> **{marker}** 本轮无需执行。\n")
                name = marker.strip("[]").replace(" ", "_") + ".txt"
                result = self.run_runner("--cmd-template", self.sentinel_template(name))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(marker, result.stdout)
                self.assert_child_not_called(name)

    def test_template_instruction_marker_below_banner_is_not_a_skip(self):
        filler = "\n".join(f"第 {i} 行正文" for i in range(40))
        self.write(
            "prompts/runtime/worker_next_run.md",
            "# Worker\n\n> **[READY]** 有任务。\n\n" + filler + "\n\n> 若顶部横幅显示 `[QUEUE EMPTY]` 请停止。\n",
        )
        result = self.run_runner("--adapter", "traecli", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIsNotNone(argv_from(result.stdout), "正文操作说明中的同名字样不应触发 0-Token 跳过")

    def test_missions_empty_skips(self):
        self.write_json("memory/worker_missions.json", default_missions(items=[]))
        result = self.run_runner("--cmd-template", self.sentinel_template())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("派单队列为空", result.stdout)
        self.assert_child_not_called()

    def test_daily_cap_reached_skips(self):
        self.write_json("db/lifecycle_policy.json", default_policy(cap=3))
        self.write_json("memory/research_frontier.json", default_frontier(date=TODAY_UTC, count=3))
        result = self.run_runner("--cmd-template", self.sentinel_template())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("上限", result.stdout)
        self.assertIn("3/3", result.stdout)
        self.assert_child_not_called()

    def test_daily_cap_counts_only_today(self):
        self.write_json("db/lifecycle_policy.json", default_policy(cap=3))
        self.write_json("memory/research_frontier.json", default_frontier(date="2020-01-01", count=99))
        result = self.run_runner("--adapter", "traecli", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIsNotNone(argv_from(result.stdout))

    def test_missing_prompt_skips(self):
        empty_root = self.tmp / "empty-repo"
        empty_root.mkdir()
        result = self.run_runner("--cmd-template", self.sentinel_template(), root=empty_root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("提示词文件不存在", result.stdout)
        self.assert_child_not_called()

    def test_busy_legacy_lock_skips(self):
        lock_path = self.write("memory/.radar.lock", json.dumps({"pid": os.getpid(), "mode": "daily-engine"}))
        before = lock_path.read_text(encoding="utf-8")
        result = self.run_runner("--cmd-template", self.sentinel_template())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("调度锁", result.stdout)
        self.assertEqual(lock_path.read_text(encoding="utf-8"), before, "预检不应修改锁文件")
        self.assert_child_not_called()

    def test_skip_lock_check_and_from_orchestrator_bypass_lock(self):
        self.write("memory/.radar.lock", json.dumps({"pid": os.getpid(), "mode": "daily-engine"}))
        for extra in (["--skip-lock-check"], ["--from-orchestrator"]):
            with self.subTest(extra=extra):
                result = self.run_runner("--adapter", "traecli", "--dry-run", *extra)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIsNotNone(argv_from(result.stdout))
                self.assertNotIn("0-Token 预检拦截", result.stdout)

    # ---------- dry-run 命令渲染 ----------

    def test_dry_run_traecli_renders_preset(self):
        result = self.run_runner("--adapter", "traecli", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        argv = argv_from(result.stdout)
        self.assertEqual(argv[:2], ["traecli", "exec"])
        self.assertEqual(len(argv), 3)
        self.assertIn("请进入", argv[2])
        self.assertIn(str(self.root), argv[2])
        self.assertIn("prompts/runtime/worker_next_run.md", argv[2])
        self.assertIn("未启动子进程", result.stdout)
        self.assertIn("daily_budget: 0/15", result.stdout)

    def test_dry_run_traecli_exec_reads_stdin(self):
        result = self.run_runner("--adapter", "traecli", "--input-mode", "stdin", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(argv_from(result.stdout), ["traecli", "exec", "-"])

    def test_dry_run_codex_renders_exec(self):
        result = self.run_runner("--adapter", "codex", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        argv = argv_from(result.stdout)
        self.assertEqual(argv[:2], ["codex", "exec"])
        self.assertIn("请进入", argv[2])

    def test_dry_run_claude_stdin_mode_drops_trigger_arg(self):
        result = self.run_runner("--adapter", "claude", "--input-mode", "stdin", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(argv_from(result.stdout), ["claude", "-p"])

    def test_dry_run_bin_override(self):
        result = self.run_runner("--adapter", "traecli", "--bin", "/opt/custom/traecli", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(argv_from(result.stdout)[0], "/opt/custom/traecli")

    def test_dry_run_custom_template_placeholders(self):
        template = "mock-cli --prompt {prompt_file} --rel {prompt_rel} --cwd {workdir} --say {trigger_text}"
        result = self.run_runner("--adapter", "generic", "--cmd-template", template, "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        argv = argv_from(result.stdout)
        self.assertEqual(argv[0], "mock-cli")
        self.assertEqual(argv[2], str(self.root / "prompts/runtime/worker_next_run.md"))
        self.assertEqual(argv[4], "prompts/runtime/worker_next_run.md")
        self.assertEqual(argv[6], str(self.root))
        self.assertIn("请进入", argv[8])
        self.assertFalse(any("{{" in token or "{" in token for token in argv), argv)

    def test_generic_without_template_fails_with_usage(self):
        result = self.run_runner("--adapter", "generic")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--cmd-template", result.stderr)

    # ---------- 真实执行、日志与增量探测 ----------

    def test_execution_writes_log_and_detects_repo_delta(self):
        code = (
            "import json, pathlib\n"
            "p = pathlib.Path('db/repos_index.json')\n"
            "d = json.loads(p.read_text(encoding='utf-8'))\n"
            "d['items']['new/repo'] = {'snapshot': {'last_read_at': '%s'}}\n"
            "d['items']['existing/repo']['snapshot']['last_read_at'] = '%s'\n"
            "p.write_text(json.dumps(d), encoding='utf-8')\n"
            "print('mock worker ran')\n"
        ) % (TODAY_UTC, TODAY_UTC)
        template = f"{sys.executable} -c {shlex.quote(code)}"
        result = self.run_runner("--cmd-template", template)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("mock worker ran", result.stdout)
        self.assertIn("检测到新增/更新深读仓：2", result.stdout)
        logs = list((self.root / "ops" / "launchd" / "logs").glob("worker_*.log"))
        self.assertEqual(len(logs), 1)
        self.assertRegex(logs[0].name, r"^worker_\d{8}-\d{6}(-\d+)?\.log$")
        content = logs[0].read_text(encoding="utf-8")
        self.assertIn("mock worker ran", content)
        self.assertIn("detected_repos_done: 2", content)
        self.assertIn("exit_code: 0", content)

    def test_stdin_mode_feeds_full_prompt(self):
        code = "import sys; print('PROMPT_LEN=%d' % len(sys.stdin.read()))"
        template = f"{sys.executable} -c {shlex.quote(code)}"
        result = self.run_runner("--input-mode", "stdin", "--cmd-template", template)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"PROMPT_LEN={len(PROMPT_OK)}", result.stdout)

    def test_timeout_returns_124_and_logs(self):
        code = "import time; time.sleep(30)"
        template = f"{sys.executable} -c {shlex.quote(code)}"
        result = self.run_runner("--timeout", "1", "--cmd-template", template, timeout=60)
        self.assertEqual(result.returncode, 124, result.stderr)
        self.assertIn("TIMEOUT", result.stdout)
        logs = list((self.root / "ops" / "launchd" / "logs").glob("worker_*.log"))
        self.assertEqual(len(logs), 1)
        content = logs[0].read_text(encoding="utf-8")
        self.assertIn("timed_out: True", content)
        self.assertIn("exit_code: 124", content)

    # ---------- --auto-post-worker 闭环 ----------

    def _write_orchestrator_stub(self):
        stub = (
            "import pathlib, sys\n"
            "pathlib.Path('post_worker_called.txt').write_text(' '.join(sys.argv[1:]), encoding='utf-8')\n"
        )
        self.write("scripts/cycle_orchestrator.py", stub)

    def test_auto_post_worker_calls_orchestrator_with_detected_count(self):
        self._write_orchestrator_stub()
        code = (
            "import json, pathlib\n"
            "p = pathlib.Path('db/repos_index.json')\n"
            "d = json.loads(p.read_text(encoding='utf-8'))\n"
            "d['items']['new/repo'] = {'snapshot': {'last_read_at': '%s'}}\n"
            "p.write_text(json.dumps(d), encoding='utf-8')\n"
        ) % TODAY_UTC
        template = f"{sys.executable} -c {shlex.quote(code)}"
        result = self.run_runner("--auto-post-worker", "--cmd-template", template)
        self.assertEqual(result.returncode, 0, result.stderr)
        marker = self.root / "post_worker_called.txt"
        self.assertTrue(marker.exists(), "detected_repos_done > 0 时应自动收尾")
        self.assertEqual(marker.read_text(encoding="utf-8"), "--mode post-worker --repos-done 1")

    def test_auto_post_worker_uses_zero_when_only_run_log_written(self):
        self._write_orchestrator_stub()
        code = (
            "import pathlib\n"
            "with pathlib.Path('memory/run_log.jsonl').open('a', encoding='utf-8') as fh:\n"
            "    fh.write('{\"mock\": true}\\n')\n"
        )
        template = f"{sys.executable} -c {shlex.quote(code)}"
        result = self.run_runner("--auto-post-worker", "--cmd-template", template)
        self.assertEqual(result.returncode, 0, result.stderr)
        marker = self.root / "post_worker_called.txt"
        self.assertTrue(marker.exists(), "有新运行日志时应执行 0 仓收尾")
        self.assertEqual(marker.read_text(encoding="utf-8"), "--mode post-worker --repos-done 0")

    def test_auto_post_worker_skips_when_no_delta(self):
        self._write_orchestrator_stub()
        code = "print('noop worker')"
        template = f"{sys.executable} -c {shlex.quote(code)}"
        result = self.run_runner("--auto-post-worker", "--cmd-template", template)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / "post_worker_called.txt").exists())
        self.assertIn("跳过自动收尾", result.stdout)

    def test_from_orchestrator_never_auto_posts(self):
        self._write_orchestrator_stub()
        code = (
            "import json, pathlib\n"
            "p = pathlib.Path('db/repos_index.json')\n"
            "d = json.loads(p.read_text(encoding='utf-8'))\n"
            "d['items']['new/repo'] = {'snapshot': {'last_read_at': '%s'}}\n"
            "p.write_text(json.dumps(d), encoding='utf-8')\n"
        ) % TODAY_UTC
        template = f"{sys.executable} -c {shlex.quote(code)}"
        result = self.run_runner("--from-orchestrator", "--auto-post-worker", "--cmd-template", template)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / "post_worker_called.txt").exists(), "父进程持锁时严禁递归收尾")
        self.assertIn("不递归调用 post-worker", result.stdout)

    # ---------- 静态安全约束 ----------

    def test_worker_runner_has_no_permanent_delete_api(self):
        source = RUNNER.read_text(encoding="utf-8")
        for token in (".unlink(", "os.remove(", "shutil.rmtree("):
            self.assertNotIn(token, source, f"worker_runner.py 不允许出现永久删除 API：{token}")


class ManageLaunchdScriptTest(unittest.TestCase):
    LABEL = LABEL

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.installed = Path.home() / "Library" / "LaunchAgents" / f"{self.LABEL}.plist"
        self.local_plist = REPO_ROOT / "ops" / "launchd" / f"{self.LABEL}.local.plist"

    def snapshot(self, path):
        if path.exists():
            return path.stat().st_mtime_ns
        return None

    def run_manage(self, *args):
        return subprocess.run(
            ["bash", str(MANAGE), *args],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=120,
        )

    def test_bash_syntax_check(self):
        result = subprocess.run(["bash", "-n", str(MANAGE)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_dry_run_renders_clean_plist(self):
        out = self.tmp / "test.plist"
        installed_before = self.snapshot(self.installed)
        local_before = self.snapshot(self.local_plist)

        result = self.run_manage("dry-run", "--output", str(out), "--hour", "8", "--minute", "30")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(out.exists())
        content = out.read_text(encoding="utf-8")
        self.assertNotIn("{{", content)
        self.assertNotIn("}}", content)
        self.assertIn("<integer>8</integer>", content)
        self.assertIn("<integer>30</integer>", content)
        self.assertIn(str(REPO_ROOT), content)
        self.assertIn("cycle_orchestrator.py", content)
        self.assertNotIn("--exec-worker-cmd", content)
        self.assertIn("8:30", result.stdout)
        dirs = plistlib.loads(out.read_bytes())["EnvironmentVariables"]["PATH"].split(os.pathsep)
        local_bin = str(Path.home() / ".local" / "bin")
        self.assertEqual(dirs.count(local_bin), 1)
        self.assertLess(dirs.index(local_bin), dirs.index("/opt/homebrew/bin"))

        if sys.platform == "darwin" and shutil_which("plutil"):
            lint = subprocess.run(["plutil", "-lint", str(out)], capture_output=True, text=True)
            self.assertEqual(lint.returncode, 0, lint.stdout + lint.stderr)

        self.assertEqual(self.snapshot(self.installed), installed_before, "dry-run 不得触碰真实 ~/Library/LaunchAgents")
        self.assertEqual(self.snapshot(self.local_plist), local_before, "指定 --output 时不应改写仓库内 local plist")

    def test_dry_run_with_worker_cmd_renders_extra_args(self):
        out = self.tmp / "worker.plist"
        result = self.run_manage(
            "dry-run",
            "--output",
            str(out),
            "--worker-cmd",
            "python3 scripts/worker_runner.py --adapter traecli --from-orchestrator",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        content = out.read_text(encoding="utf-8")
        self.assertNotIn("{{", content)
        self.assertIn("<string>--exec-worker-cmd</string>", content)
        self.assertIn("worker_runner.py --adapter traecli --from-orchestrator", content)
        self.assertIn("已启用", result.stdout)
        if sys.platform == "darwin" and shutil_which("plutil"):
            lint = subprocess.run(["plutil", "-lint", str(out)], capture_output=True, text=True)
            self.assertEqual(lint.returncode, 0, lint.stdout + lint.stderr)

    def test_default_subcommand_is_dry_run(self):
        out = self.tmp / "default.plist"
        result = self.run_manage("--output", str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(out.exists())
        self.assertIn("dry-run", result.stdout.lower())

    def test_invalid_hour_rejected(self):
        result = self.run_manage("dry-run", "--output", str(self.tmp / "bad.plist"), "--hour", "25")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--hour", result.stderr)
        self.assertFalse((self.tmp / "bad.plist").exists())

    def test_unknown_command_rejected(self):
        result = self.run_manage("definitely-not-a-command")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("未知参数或子命令", result.stderr)


if __name__ == "__main__":
    unittest.main()
