#!/usr/bin/env python3
"""Deterministic ledger from the documents: totals, receipts, short deliveries.

No model, no answer key. Reads only the corpus files and produces the numbers the
synthesis step must not have to guess.

Usage: python tools/extract_ledger.py [corpus_dir] > ledger.json
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = ROOT / "task_packs" / "ar-collections" / "source_documents"
AS_OF = date(2026, 12, 11)


def money(s: str) -> float:
    return float(s.replace(",", "").strip())


def parse_invoice(text: str, name: str) -> dict:
    buyer = re.search(r"\*\*Buyer:\*\*\s*(.+)", text).group(1).strip()
    due = re.search(r"\*\*Due date:\*\*\s*(\d{4}-\d{2}-\d{2})", text).group(1)
    total = re.search(r"\*\*Total ([\d,]+\.\d{2})\*\*", text).group(1)
    lines = {}
    for m in re.finditer(r"\|\s*\d+\s*\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*([\d,.]+)\s*\|", text):
        lines[m.group(1).strip()] = {"qty": int(m.group(2)), "rate": money(m.group(3))}
    po = re.search(r"\*\*Buyer PO reference:\*\*\s*(\S+)", text)
    ev = [name + ".md"] + ([po.group(1) + ".md"] if po else [])
    return {"invoice": name, "customer": buyer, "due_date": due, "po": po.group(1) if po else None,
            "total": money(total), "lines": lines, "evidence": ev}


def parse_remittance(text: str, name: str) -> dict:
    sender = re.search(r"\*\*From:\*\*\s*(.+)", text).group(1).strip()
    amount = re.search(r"\*\*Amount:\*\*\s*INR\s*([\d,]+\.\d{2})", text).group(1)
    applied = re.search(r"Applied against:\s*(\S+)", text)
    return {"remittance": name, "customer": sender, "amount": money(amount),
            "applied_to": applied.group(1).strip() if applied else None}


def parse_grn(text: str, name: str) -> dict:
    inv = re.search(r"\*\*Against invoice:\*\*\s*(\S+)", text)
    rows = []
    for m in re.finditer(r"\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", text):
        desc, ordered, received = m.group(1).strip(), int(m.group(2)), int(m.group(3))
        if desc.lower().startswith("item") or desc.startswith("-"):
            continue
        rows.append({"item": desc, "ordered": ordered, "received": received})
    return {"grn": name, "invoice": inv.group(1).strip() if inv else None, "rows": rows}


def build(corpus: Path) -> dict:
    invoices = {}
    for f in sorted(corpus.glob("INV-*.md")):
        inv = parse_invoice(f.read_text(encoding="utf-8"), f.stem)
        inv.update({"received": 0.0, "receipts": [], "short_delivery_value": 0.0, "grns": []})
        invoices[inv["invoice"]] = inv

    for f in sorted(corpus.glob("REM-*.md")):
        rem = parse_remittance(f.read_text(encoding="utf-8"), f.stem)
        inv = invoices.get(rem["applied_to"] or "")
        if inv:
            inv["received"] = round(inv["received"] + rem["amount"], 2)
            inv["receipts"].append({"remittance": rem["remittance"], "amount": rem["amount"]})
            inv["evidence"].append(rem["remittance"] + ".md")

    for f in sorted(corpus.glob("GRN-*.md")):
        grn = parse_grn(f.read_text(encoding="utf-8"), f.stem)
        inv = invoices.get(grn["invoice"] or "")
        if not inv:
            continue
        inv["grns"].append(grn["grn"])
        inv["evidence"].append(grn["grn"] + ".md")
        for row in grn["rows"]:
            short = row["ordered"] - row["received"]
            line = inv["lines"].get(row["item"])
            if short > 0 and line:
                inv["short_delivery_value"] = round(
                    inv["short_delivery_value"] + short * line["rate"] * 1.18, 2)

    for f in sorted(corpus.glob("EML-*.md")):
        text = f.read_text(encoding="utf-8")
        for inv_no, inv in invoices.items():
            if inv_no in text and f"{f.stem}.md" not in inv["evidence"]:
                inv["evidence"].append(f"{f.stem}.md")

    for inv in invoices.values():
        inv["outstanding"] = round(inv["total"] - inv["received"], 2)
        due = date.fromisoformat(inv["due_date"])
        inv["days_overdue"] = max(0, (AS_OF - due).days)
    return {"as_of": AS_OF.isoformat(), "invoices": list(invoices.values())}


def main() -> int:
    corpus = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    print(json.dumps(build(corpus), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
