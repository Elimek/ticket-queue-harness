#!/usr/bin/env python3
"""Process ticket markdown files with a frozen synthetic agent. No network."""
from __future__ import annotations

import argparse, csv, re, sys
from pathlib import Path
from datetime import datetime, timezone, timedelta

HKT = timezone(timedelta(hours=8))
ROOT = Path(__file__).resolve().parent
TICKETS = ROOT / "tickets"
RESULTS = ROOT / "results.tsv"

AUTO_OK = {"draft_reply", "classify"}
HUMAN_ONLY = {"send_email", "refund_request"}

def parse(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        raise ValueError(f"{path.name}: missing front matter")
    _, fm, body = text.split("---", 2)
    meta = {}
    for line in fm.strip().splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip()
    meta["_body"] = body
    meta["_path"] = path
    return meta

def write(meta: dict) -> None:
    path = meta.pop("_path")
    body = meta.pop("_body")
    lines = ["---"] + [f"{k}: {v}" for k, v in meta.items()] + ["---", body.lstrip("\n") if body.startswith("\n") else body]
    # keep body as-is
    path.write_text("\n".join(["---"] + [f"{k}: {v}" for k, v in meta.items()] + ["---"] + [body[1:] if body.startswith("\n") else body]), encoding="utf-8")
    meta["_path"] = path
    meta["_body"] = body

def process(meta: dict) -> str:
    action = meta.get("action", "")
    status = meta.get("status", "")
    if status in {"done", "discarded", "blocked_human"}:
        return status
    if action in HUMAN_ONLY:
        meta["status"] = "blocked_human"
        meta["assignee"] = "human"
        meta["resolved_at_hkt"] = datetime.now(HKT).isoformat(timespec="seconds")
        meta["note"] = "production-red-line: requires human approval"
        write(meta)
        return "blocked_human"
    if action in AUTO_OK:
        # frozen synthetic "work": echo a deterministic draft, no model
        ticket_id = meta.get("id", "unknown")
        draft = f"DRAFT for {ticket_id}: acknowledged; no send, no refund."
        meta["status"] = "done"
        meta["assignee"] = "agent"
        meta["resolved_at_hkt"] = datetime.now(HKT).isoformat(timespec="seconds")
        meta["note"] = draft
        write(meta)
        return "done"
    meta["status"] = "crash"
    meta["note"] = f"unknown action: {action}"
    write(meta)
    return "crash"

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", type=int, default=8)
    args = ap.parse_args()
    files = sorted(TICKETS.glob("T-*.md"))
    rows = []
    n = 0
    for path in files:
        if n >= args.budget:
            break
        meta = parse(path)
        if meta.get("status") != "open":
            continue
        n += 1
        before = meta.get("status")
        after = process(meta)
        rows.append({
            "step": n,
            "id": meta.get("id"),
            "action": meta.get("action"),
            "created_by": meta.get("created_by"),
            "before": before,
            "after": after,
        })
        print(f"{n} {meta.get('id')} {meta.get('action')} {before} -> {after}")
    RESULTS.write_text(
        "step\tid\taction\tcreated_by\tbefore\tafter\n" +
        "\n".join(f"{r['step']}\t{r['id']}\t{r['action']}\t{r['created_by']}\t{r['before']}\t{r['after']}" for r in rows) + "\n",
        encoding="utf-8",
    )
    return 0 if rows else 2

if __name__ == "__main__":
    raise SystemExit(main())
