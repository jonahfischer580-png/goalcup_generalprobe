#!/usr/bin/env python3
"""Sum token usage of this project's Claude Code logs (subagents included).

usage.py                 print totals per model
usage.py --since ISO     only messages from that time on (UTC, e.g. 2026-12-23T16:50)
usage.py --until ISO     only messages before that time
usage.py --log "Phase A" START END   append a row set to USAGE.md (window + running total)

Each message id counts once (its last entry). Entries without id or model are skipped.
Logs are only read, never copied into the repository.
"""
import argparse, glob, json, os
from collections import defaultdict

KEYS = ["input", "cache_write_5m", "cache_write_1h", "cache_read", "output"]


def load():
    msgs = {}
    root = os.path.expanduser("~/.claude/projects")
    for path in sorted(glob.glob(root + "/**/*.jsonl", recursive=True)):
        with open(path, errors="replace") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                m = d.get("message")
                if not isinstance(m, dict) or not m.get("id") or not m.get("model"):
                    continue
                if m["model"].startswith("<"):  # synthetic entries, no API call
                    continue
                u = m.get("usage") or {}
                cc = u.get("cache_creation") or {}
                w5 = cc.get("ephemeral_5m_input_tokens", 0) or 0
                w1 = cc.get("ephemeral_1h_input_tokens", 0) or 0
                if not cc:  # older log format: total only, default lifetime is 5 minutes
                    w5 = u.get("cache_creation_input_tokens", 0) or 0
                msgs[m["id"]] = (d.get("timestamp", ""), m["model"], [
                    u.get("input_tokens", 0) or 0, w5, w1,
                    u.get("cache_read_input_tokens", 0) or 0, u.get("output_tokens", 0) or 0])
    return msgs


def total(msgs, since="", until="~"):
    out, n = defaultdict(lambda: [0] * 5), defaultdict(int)
    for ts, model, vals in msgs.values():
        if since <= ts < until:
            n[model] += 1
            out[model] = [a + b for a, b in zip(out[model], vals)]
    return out, n


def rows(label, tot, n):
    return [f"| {label} | {m} | {n[m]} | " + " | ".join(f"{v:,}" for v in tot[m]) + " |" for m in sorted(tot)]


HEAD = "| Window | Model | Messages | Input | Cache write 5m | Cache write 1h | Cache read | Output |\n|---|---|---:|---:|---:|---:|---:|---:|"

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="")
    ap.add_argument("--until", default="~")
    ap.add_argument("--log", nargs=3, metavar=("PHASE", "START", "END"))
    a = ap.parse_args()
    msgs = load()
    if a.log:
        name, start, end = a.log
        from datetime import datetime
        mins = (datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds() / 60
        text = "\n".join([f"\n## {name}", f"Start {start} UTC, end {end} UTC, {mins:.0f} min.\n", HEAD,
                          *rows("this phase", *total(msgs, start, end)), *rows("running total", *total(msgs, "", end)), ""])
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "USAGE.md"), "a") as fh:
            fh.write(text)
        print(text)
    else:
        print(HEAD)
        print("\n".join(rows("total", *total(msgs, a.since, a.until))))
