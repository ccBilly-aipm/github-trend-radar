import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import cycle_orchestrator as cycle


class PostWorkerTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.state = Path(temp.name) / "research_frontier.json"
        self.state.write_text('{"cycle_number": 1, "circuit_breaker": {"open": false}}')
        replacements = patch.multiple(cycle, FRONTIER_PATH=self.state, MEMORY_DIR=self.state.parent)
        replacements.start()
        self.addCleanup(replacements.stop)

    def test_scan_failure_stops_before_accounting(self):
        calls = []

        def fail_scan(title, script, args):
            calls.append((script, args))
            return 7 if script == "lifecycle_scan.py" else 0

        with patch.object(cycle, "run_step", side_effect=fail_scan):
            self.assertEqual(cycle.mode_post_worker(3), 7)
        self.assertEqual(calls[-1], ("lifecycle_scan.py", ["--scan"]))
        self.assertEqual(json.loads(self.state.read_text())["cycle_number"], 1)

    def test_dashboard_retry_counts_the_batch_once(self):
        def fail_dashboard(title, script, args):
            return 9 if args == ["--build-dashboard"] else 0

        with patch.object(cycle, "run_step", side_effect=fail_dashboard):
            self.assertEqual(cycle.mode_post_worker(3), 9)
        with patch.object(cycle, "run_step", return_value=0):
            self.assertEqual(cycle.mode_post_worker(3), 0)
        state = json.loads(self.state.read_text())
        self.assertEqual(state["cycle_number"], 2)
        self.assertEqual(state["daily_worker_reads"]["count"], 3)
        self.assertNotIn("_pending_post_worker", state)


if __name__ == "__main__":
    unittest.main()
