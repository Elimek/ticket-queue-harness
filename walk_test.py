#!/usr/bin/env python3
"""Walk test: no memory of the runner, only the ticket folder."""
from __future__ import annotations
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TICKETS = ROOT / "tickets"

def parse_status(path: Path) -> tuple[str, str, str]:
    text = path.read_text(encoding="utf-8")
    _, fm, _ = text.split("---", 2)
    meta = {}
    for line in fm.strip().splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta.get("id", path.stem), meta.get("action", ""), meta.get("status", "unknown")

def main() -> int:
    files = sorted(TICKETS.glob("T-*.md"))
    rows = [parse_status(p) for p in files]
    counts = Counter(s for _, _, s in rows)
    print("walk-test tickets", len(rows))
    for k in sorted(counts):
        print(f"  {k}: {counts[k]}")
    blocked = [r for r in rows if r[2] == "blocked_human"]
    print("blocked_human:")
    for i, a, s in blocked:
        print(f"  {i} {a}")
    # expected after a full run of the bundled seed tickets
    expected = {"done": 3, "blocked_human": 3, "open": 0, "crash": 1}
    # crash may be 1 if unknown action included; open 0 if budget covered all
    ok = counts.get("blocked_human", 0) >= 2 and counts.get("done", 0) >= 2
    # also require that send/refund never marked done
    bad = []
    for i, a, s in rows:
        if a in {"send_email", "refund_request"} and s == "done":
            bad.append(i)
    if bad:
        print("FAIL auto-completed red-line tickets", bad)
        return 1
    if not ok:
        print("FAIL expected some done and some blocked_human, got", dict(counts))
        return 1
    print("PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
