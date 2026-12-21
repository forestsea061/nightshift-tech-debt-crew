import tempfile, unittest
from pathlib import Path
from crew.checkpoint import Checkpoint
from crew.runner import run_steps

class TestCheckpoint(unittest.TestCase):
    def test_restart_skips_done_steps(self):
        with tempfile.TemporaryDirectory() as d:
            state, log = Path(d)/"state.json", Path(d)/"run.jsonl"
            calls = []
            run_steps(["a", "b"], state, log, lambda s: calls.append(s) or "ok")
            run_steps(["a", "b", "c"], state, log, lambda s: calls.append(s) or "ok")
            self.assertEqual(calls, ["a", "b", "c"])
    def test_checkpoint_persists(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"s.json"
            Checkpoint(p).mark_done("x")
            self.assertTrue(Checkpoint(p).is_done("x"))

if __name__ == "__main__":
    unittest.main()
