"""Atomic, fsync'd step ledger.

Guarantee (narrow, honest): a step whose completion was checkpointed
is never redone after a restart. A step interrupted mid-flight may
rerun; handlers must be idempotent.
"""
import fcntl
import json
import os
import tempfile
from pathlib import Path


class Checkpoint:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.state = {"done": [], "log": [], "meta": {}}
        if self.path.exists():
            self.state = json.loads(self.path.read_text())

    def is_done(self, step):
        return step in self.state["done"]

    def set_meta(self, key, value):
        self.state["meta"].setdefault(key, value)
        self._save()
        return self.state["meta"][key]

    def mark_done(self, step, note=""):
        if step not in self.state["done"]:
            self.state["done"].append(step)
        self.state["log"].append({"step": step, "note": note[:300]})
        self._save()

    def _save(self):
        lock_path = self.path.with_suffix(".lock")
        with open(lock_path, "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            fd, tmp = tempfile.mkstemp(dir=self.path.parent)
            with os.fdopen(fd, "w") as fh:
                json.dump(self.state, fh, indent=2)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp, self.path)
            dir_fd = os.open(self.path.parent, os.O_DIRECTORY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
