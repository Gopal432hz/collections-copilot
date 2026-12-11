#!/usr/bin/env python3
"""Turn a worklist.json into a collections brief in markdown.

Usage: python tools/build_brief.py worklist.json > collections-brief.md
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict


def money(x: float) -> str:
    return f"{x:,.0f}"


def main() -> int:
    rows = json.load(open(sys.argv[1], encoding="utf-8"))["invoices"]
    by_cust = defaultdict(list)
    for r in rows:
        by_cust[r["customer"]].append(r)

    total_out = sum(r["outstanding"] for r in rows)
    total_disp = sum(r.get("disputed_amount", 0) for r in rows)
    ranked = sorted(by_cust.items(),
                    key=lambda kv: -(sum(r["outstanding"] - r.get("disputed_amount", 0) for r in kv[1])))

    print("# Collections brief\n")
    print(f"As of 2026-12-11. {len(rows)} invoices across {len(by_cust)} customers. "
          f"Outstanding {money(total_out)} INR, of which {money(total_disp)} INR is disputed, "
          f"leaving {money(total_out - total_disp)} INR recoverable now.\n")
    print("## Worklist, ranked by cash recoverable now\n")
    print("| # | Customer | Outstanding | Disputed | Recoverable | Oldest days | Priority |")
    print("|---|----------|------------:|---------:|------------:|------------:|----------|")
    for i, (cust, invs) in enumerate(ranked, start=1):
        out = sum(r["outstanding"] for r in invs)
        disp = sum(r.get("disputed_amount", 0) for r in invs)
        age = max((r["days_overdue"] for r in invs), default=0)
        pri = "high" if any(r.get("priority") == "high" for r in invs) else (
            "medium" if any(r.get("priority") == "medium" for r in invs) else "low")
        print(f"| {i} | {cust} | {money(out)} | {money(disp)} | {money(out-disp)} | {age} | {pri} |")

    print("\n## Customer detail\n")
    for cust, invs in ranked:
        print(f"### {cust}\n")
        for r in sorted(invs, key=lambda x: -x["outstanding"]):
            flag = "disputed" if r.get("disputed_amount", 0) > 0 else r["status"]
            print(f"- **{r['invoice']}** {money(r['total'])} INR, received {money(r['received'])}, "
                  f"outstanding {money(r['outstanding'])} ({flag}, {r['days_overdue']} days past due)")
            if r.get("dispute_reason"):
                print(f"  - {r['dispute_reason']}")
            if r.get("evidence"):
                print(f"  - evidence: {', '.join(r['evidence'])}")
            if r.get("next_action"):
                print(f"  - next: {r['next_action']}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
