"""Night Shift crew: Omega plans, Tirion codes, SonarQube Cloud is read
each round, tests gate the round, checkpoint makes restarts safe.

One round every ~15 minutes for >=6 hours. Every event is appended to
runs/events.jsonl with UTC + CST timestamps. Failed rounds are kept.
Model calls record model name, duration and 429/switch events.
"""
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from crew.checkpoint import Checkpoint  # noqa: E402
from crew.sonar import snapshot as sonar_snapshot  # noqa: E402

CST = timezone(timedelta(hours=8))
RUNS = ROOT / "runs"
EVENTS = RUNS / "events.jsonl"
OMEGA_MODEL = "zai:glm-4.5-flash"  # explicit; default glm-4.6 is not used
ROUND_SECONDS = int(os.environ.get("NIGHTSHIFT_ROUND_SECONDS", "900"))
TOTAL_SECONDS = int(os.environ.get("NIGHTSHIFT_TOTAL_SECONDS", str(6 * 3600 + 600)))


def now():
    return datetime.now(timezone.utc)


def log(event, **fields):
    RUNS.mkdir(parents=True, exist_ok=True)
    rec = {
        "ts_utc": now().isoformat(),
        "ts_cst": now().astimezone(CST).isoformat(),
        "event": event,
        **fields,
    }
    with open(EVENTS, "a") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    print(json.dumps(rec, ensure_ascii=False), flush=True)
    return rec


def run_cmd(argv, cwd, timeout, label, model):
    started = time.time()
    try:
        proc = subprocess.run(argv, cwd=cwd, timeout=timeout,
                              capture_output=True, text=True)
        out = (proc.stdout or "") + (proc.stderr or "")
        rc = proc.returncode
    except subprocess.TimeoutExpired as exc:
        out = ((exc.stdout or b"").decode(errors="replace")
               if isinstance(exc.stdout, bytes) else (exc.stdout or ""))
        rc = "timeout"
    dur = round(time.time() - started, 1)
    rate_limited = "429" in out
    log("model_call", label=label, model=model, rc=rc, duration_s=dur,
        rate_limited_429=rate_limited, output_tail=out[-500:])
    return rc, out, dur, rate_limited


def omega_plan(task, sonar):
    prompt = (
        "You are Omega, orchestrator of an unattended tech-debt night crew. "
        f"SonarQube Cloud snapshot: {json.dumps(sonar)}. "
        f"Next queued task: {task}. "
        "Reply with a short plan (max 5 lines): what to change, how to verify. "
        "Do not edit files."
    )
    argv = ["npx", "-y", "@future-agi/omega", "chat", "--backend", "zai",
            "--model", "glm-4.5-flash", "--workspace", str(ROOT),
            "--no-tui", "--lean", prompt]
    rc, out, dur, limited = run_cmd(argv, ROOT, 420, "omega_plan", OMEGA_MODEL)
    if limited or rc != 0:
        log("model_switch", label="omega_plan", from_model=OMEGA_MODEL,
            to_model="google:gemini-3.5-flash-lite", reason="429_or_error")
        argv[argv.index("zai")] = "google"
        argv[argv.index("glm-4.5-flash")] = "gemini-3.5-flash-lite"
        rc, out, dur, limited = run_cmd(argv, ROOT, 300, "omega_plan_google",
                                        "google:gemini-3.5-flash-lite")
    return out[-1500:]


def tirion_fix(task, plan):
    prompt = (
        f"Tech-debt task: {task}\nPlan from Omega:\n{plan}\n"
        "Work only inside target/. Make the smallest correct change, "
        "keep existing tests passing, add a test if the task asks for one. "
        "Then run: python3 -m unittest discover -s target/tests -v"
    )
    argv = [str(Path.home() / ".local/bin/tirion"), "--prompt", prompt]
    rc, out, dur, limited = run_cmd(argv, ROOT, 900, "tirion_fix",
                                    "tirion-default")
    return rc, out


def verify():
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "target/tests"],
        cwd=ROOT, capture_output=True, text=True, timeout=300)
    ok = proc.returncode == 0
    log("verify", tests_pass=ok, output_tail=(proc.stdout + proc.stderr)[-500:])
    return ok


def morning_report(ckpt, started_iso):
    lines = [
        "# Morning report — Night Shift tech-debt crew",
        f"Run started (UTC): {started_iso}",
        f"Report generated (UTC): {now().isoformat()}",
        f"Report generated (CST): {now().astimezone(CST).isoformat()}",
        "",
        "## Completed checkpointed steps",
    ]
    for entry in ckpt.state["log"]:
        lines.append(f"- {entry['step']}: {entry['note']}")
    lines += ["", "Failures, 429s and restarts are in runs/events.jsonl, unedited."]
    (RUNS / "morning-report.md").write_text("\n".join(lines) + "\n")
    log("morning_report_written", steps=len(ckpt.state["log"]))


def main():
    RUNS.mkdir(parents=True, exist_ok=True)
    ckpt = Checkpoint(RUNS / "checkpoint.json")
    started_iso = ckpt.set_meta("started_utc", now().isoformat())
    started = datetime.fromisoformat(started_iso)
    tasks = json.loads((ROOT / "tasks.json").read_text())
    log("process_start", pid=os.getpid(), run_started_utc=started_iso,
        run_started_cst=started.astimezone(CST).isoformat(),
        host="muse-vm", round_seconds=ROUND_SECONDS, total_seconds=TOTAL_SECONDS)
    while True:
        elapsed = (now() - started).total_seconds()
        pending = [t for t in tasks if not ckpt.is_done(t["id"])]
        if elapsed >= TOTAL_SECONDS and not pending:
            break
        if elapsed >= TOTAL_SECONDS + 3600:
            log("hard_stop", elapsed_s=int(elapsed))
            break
        if not pending:
            log("queue_empty_waiting", elapsed_s=int(elapsed))
            time.sleep(min(ROUND_SECONDS, max(10, TOTAL_SECONDS - elapsed)))
            continue
        task = pending[0]
        round_started = time.time()
        log("round_start", task_id=task["id"], task=task["title"],
            elapsed_s=int(elapsed))
        try:
            sonar = sonar_snapshot()
            log("sonar_snapshot", **sonar)
        except Exception as exc:  # keep the round honest, keep going
            sonar = {"error": repr(exc)}
            log("sonar_error", error=repr(exc))
        try:
            plan = omega_plan(task["title"], sonar)
            rc, _out = tirion_fix(task["title"], plan)
            ok = verify()
            status = "done" if ok else "tests_failed"
            ckpt.mark_done(task["id"], note=f"{status}; tirion_rc={rc}")
            log("round_done", task_id=task["id"], status=status,
                duration_s=round(time.time() - round_started, 1))
        except Exception as exc:
            log("round_failed", task_id=task["id"], error=repr(exc))
            ckpt.mark_done(task["id"], note=f"failed: {exc!r}"[:300])
        morning_report(ckpt, started_iso)
        wait = ROUND_SECONDS - (time.time() - round_started)
        if wait > 0:
            log("sleep_until_next_round", seconds=int(wait))
            end = time.time() + wait
            while time.time() < end:
                time.sleep(min(60, max(1, end - time.time())))
                if time.time() < end:
                    log("heartbeat", elapsed_s=int((now() - started).total_seconds()))
    morning_report(ckpt, started_iso)
    log("run_complete", elapsed_s=int((now() - started).total_seconds()),
        steps_done=len(ckpt.state["done"]))
    (RUNS / "DONE").write_text(now().isoformat() + "\n")


if __name__ == "__main__":
    main()
