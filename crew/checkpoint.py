import json, os, tempfile
from pathlib import Path

class Checkpoint:
    """Crash-safe step ledger: completed steps are never redone after a restart."""
    def __init__(self, path):
        self.path = Path(path)
        self.state = {"done": [], "log": []}
        if self.path.exists():
            self.state = json.loads(self.path.read_text())
    def is_done(self, step):
        return step in self.state["done"]
    def mark_done(self, step, note=""):
        if step not in self.state["done"]:
            self.state["done"].append(step)
        self.state["log"].append({"step": step, "note": note})
        self._save()
    def _save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.path.parent)
        with os.fdopen(fd, "w") as fh:
            json.dump(self.state, fh, indent=2)
        os.replace(tmp, self.path)
