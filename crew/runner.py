import json, time
from datetime import datetime, timezone
from pathlib import Path
from crew.checkpoint import Checkpoint

def log_event(log_path, event, **fields):
    record = {"ts": datetime.now(timezone.utc).isoformat(), "event": event, **fields}
    with open(log_path, "a") as fh:
        fh.write(json.dumps(record) + "\n")
    return record

def run_steps(steps, state_path, log_path, handler):
    """Run each step once; on restart, finished steps are skipped (pull-the-plug safe)."""
    ckpt = Checkpoint(state_path)
    for step in steps:
        if ckpt.is_done(step):
            log_event(log_path, "skip_done", step=step)
            continue
        log_event(log_path, "start", step=step)
        result = handler(step)
        ckpt.mark_done(step, note=str(result)[:200])
        log_event(log_path, "done", step=step, result=str(result)[:200])
    log_event(log_path, "run_complete", steps=len(steps))
