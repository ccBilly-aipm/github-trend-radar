"""Exercise the public scan commands against disposable assets."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class LifecycleScanTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        scripts = self.root / "scripts"
        scripts.mkdir()
        for name in ("github_api.py", "lifecycle_scan.py", "lifecycle_manager.py"):
            shutil.copyfile(SCRIPTS / name, scripts / name)
        db = self.root / "db"
        (db / "repos").mkdir(parents=True)
        card = "db/repos/example__approved.md"
        (self.root / card).write_text("approved card fixture")
        for name, value in {
            "lifecycle_policy": {},
            "scoring_model": {},
            "seeds": {},
            "repos_index": {"items": {"example/approved": {
                "lifecycle_state": "purge_approved", "card_path": card}}},
            "builders_index": {"items": {"inactive": {"tier": "B"}}},
            "tombstones": {"items": {"example/approved": {
                "reason": "superseded", "no_distillable_value": True}}},
        }.items():
            (db / f"{name}.json").write_text(json.dumps(value))
        self.report = self.root / "memory" / "lifecycle_report.json"

    def cli(self, entry, *args):
        return subprocess.run(
            [sys.executable, str(self.root / "scripts" / entry), *args],
            cwd=self.root, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            capture_output=True, text=True,
        )

    def assets(self):
        return {p: p.read_bytes() for p in self.root.rglob("*")
                if p.is_file() and p != self.report}

    def test_both_scan_commands_preserve_even_approved_assets(self):
        before = self.assets()
        for entry in ("lifecycle_scan.py", "lifecycle_manager.py"):
            with self.subTest(entry=entry):
                run = self.cli(entry, "--scan")
                self.assertEqual(run.returncode, 0, run.stderr)
                report = json.loads(self.report.read_text())
                self.assertEqual([r["full_name"] for r in report["purge_approved"]],
                                 ["example/approved"])
                self.assertEqual(self.assets(), before)

    def test_scan_and_apply_cannot_be_combined(self):
        before = self.assets()
        for entry in ("lifecycle_scan.py", "lifecycle_manager.py"):
            run = self.cli(entry, "--scan", "--apply-approved")
            self.assertEqual(run.returncode, 2, run.stderr)
        self.assertFalse(self.report.exists())
        self.assertEqual(self.assets(), before)

    def test_invalid_input_preserves_previous_report(self):
        self.report.parent.mkdir()
        self.report.write_text('{"previous": true}')
        (self.root / "db" / "repos_index.json").write_text("{")
        run = self.cli("lifecycle_scan.py", "--scan")
        self.assertNotEqual(run.returncode, 0)
        self.assertIn("repos_index.json", run.stderr)
        self.assertEqual(self.report.read_text(), '{"previous": true}')


if __name__ == "__main__":
    unittest.main()
