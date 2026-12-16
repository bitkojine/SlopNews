"""Append successful, failed and manual episode phases to a portable JSONL log."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def iso(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat(timespec="milliseconds")


def timestamp(value):
    try:
        return float(value)
    except ValueError:
        date = datetime.fromisoformat(value)
        if date.tzinfo is None:
            raise ValueError("Use timestamps with a UTC offset")
        return date.timestamp()


def append(path, phase, start, end, status, *, duration=None, kind="manual", note=None):
    if end < start:
        raise ValueError("Phase end must not precede its start")
    row = {
        "phase": phase,
        "started_at": iso(start),
        "finished_at": iso(end),
        "seconds": round(end - start if duration is None else duration, 3),
        "exit_code": status,
        "kind": kind,
        "run": os.environ.get("SLOPNEWS_TIMING_RUN", "episode"),
    }
    if note:
        row["note"] = note
    line = (json.dumps(row, ensure_ascii=False) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_APPEND | os.O_CREAT | os.O_WRONLY, 0o600)
    try:
        if os.write(fd, line) != len(line):
            raise OSError("Incomplete timing record")
    finally:
        os.close(fd)


def run(path, phase, command):
    start, tick = time.time(), time.monotonic()
    status = 1
    try:
        status = subprocess.run(command, check=False).returncode
        if status < 0:
            status = 128 - status
        return status
    except KeyboardInterrupt:
        status = 130
        raise
    finally:
        append(path, phase, start, time.time(), status,
               duration=time.monotonic() - tick, kind="command")


def report(path):
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    rows.sort(key=lambda row: row["started_at"])
    print("# SlopNews episode timing\n")
    print("Elapsed seconds. Steps may overlap or contain substeps; do not sum them.")
    if rows:
        first = min(timestamp(r["started_at"]) for r in rows)
        last = max(timestamp(r["finished_at"]) for r in rows)
        print(f"\nTracked wall-clock span: {last - first:.3f} s.")
    print("\n| Run | Phase | Start (UTC) | End (UTC) | Seconds | Result |")
    print("|---|---|---|---|---:|---|")
    def cell(value):
        return str(value).replace("|", r"\|").replace("\n", " ")
    for row in rows:
        note = ("; " + row["note"]) if row.get("note") else ""
        result = ("OK" if row["exit_code"] == 0 else f"exit {row['exit_code']}") + note
        print("| " + " | ".join(map(cell, (
            row["run"], row["phase"], row["started_at"], row["finished_at"],
            f"{row['seconds']:.3f}", result,
        ))) + " |")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", type=Path, default=Path(os.environ.get(
        "SLOPNEWS_TIMING_LOG", "Timing.jsonl")))
    actions = parser.add_subparsers(dest="action", required=True)
    wrapped = actions.add_parser("run")
    wrapped.add_argument("phase")
    wrapped.add_argument("command", nargs=argparse.REMAINDER)
    record = actions.add_parser("record")
    record.add_argument("phase")
    record.add_argument("start", type=timestamp)
    record.add_argument("end", type=timestamp)
    record.add_argument("--exit-code", type=int, default=0)
    record.add_argument("--note")
    record.add_argument("--kind", default="manual", choices=["manual", "total"])
    actions.add_parser("report")
    args = parser.parse_args()
    if args.action == "run":
        command = args.command[1:] if args.command[:1] == ["--"] else args.command
        if not command:
            parser.error("run requires a command")
        return run(args.log, args.phase, command)
    if args.action == "record":
        append(args.log, args.phase, args.start, args.end, args.exit_code,
               kind=args.kind, note=args.note)
    else:
        report(args.log)
    return 0


if __name__ == "__main__":
    sys.exit(main())
