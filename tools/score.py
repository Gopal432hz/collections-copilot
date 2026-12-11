#!/usr/bin/env python3
"""Score a Collections Copilot worklist against the synthetic answer key.

Usage: python tools/score.py results/ar-collections/worklist.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GT_PATH = ROOT / "task_packs" / "ar-collections" / "ground_truth.json"


def num(value) -> float:
    if value is None:
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).replace("INR", "").replace(",", "").replace("₹", "").strip()
    try:
        return float(text)
    except ValueError:
        return 0.0


def load_rows(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        rows = data.get("invoices") or data.get("worklist") or []
    else:
        rows = data
    if not isinstance(rows, list):
        raise SystemExit("worklist must contain a list of invoice entries")
    return [r for r in rows if isinstance(r, dict)]


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    gt = json.loads(GT_PATH.read_text(encoding="utf-8"))
    truth = {r["invoice"]: r for r in gt["invoices"]}
    got = {str(r.get("invoice", "")).strip(): r for r in load_rows(Path(sys.argv[1]))}

    covered = [inv for inv in truth if inv in got]
    missing = sorted(set(truth) - set(got))

    status_right = 0
    for inv in covered:
        want = truth[inv]["status"]
        have = str(got[inv].get("status", "")).strip().lower().replace("-", " ")
        if have == want:
            status_right += 1

    err = sum(abs(num(got[i].get("outstanding")) - truth[i]["outstanding"]) for i in covered)
    base = sum(truth[i]["outstanding"] for i in covered) or 1.0

    true_disp = {i for i in truth if truth[i].get("dispute_amount", 0) > 0}
    pred_disp = {i for i in covered if num(got[i].get("disputed_amount")) > 0}
    tp = len(true_disp & pred_disp)
    precision = tp / len(pred_disp) if pred_disp else 0.0
    recall = tp / len(true_disp) if true_disp else 0.0

    ev_ok = 0
    for inv in sorted(true_disp):
        cited = " ".join(str(x) for x in (got.get(inv, {}).get("evidence") or []))
        proof = [e for e in truth[inv]["evidence"] if e.startswith(("GRN", "EML"))]
        if proof and any(p in cited for p in proof):
            ev_ok += 1

    print("Collections Copilot scorecard")
    print(f"  invoices covered        {len(covered)}/{len(truth)}")
    if missing:
        print(f"  missing invoices        {', '.join(missing)}")
    print(f"  status correct          {status_right}/{len(covered)}")
    print(f"  outstanding error       {err:,.0f} INR ({100*err/base:.1f}% of true outstanding)")
    print(f"  dispute precision       {precision:.2f}  ({len(pred_disp)} flagged, {len(true_disp)} real)")
    print(f"  dispute recall          {recall:.2f}")
    print(f"  disputed with proof doc {ev_ok}/{len(true_disp)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
