#!/usr/bin/env python3
"""Generate a synthetic, deterministic accounts-receivable document set.

Everything here is fictional: company names, people, amounts. No real client,
employer or personal documents are used anywhere.

The corpus is messy on purpose: invoices that disagree with purchase orders,
delivery notes that show short receipt, remittance advices that quote the wrong
invoice number, and customer emails that dispute a line without naming it.
ground_truth.json holds the answer key so a run can be scored.
"""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "task_packs" / "ar-collections"
DOCS = PACK / "source_documents"

SELLER = {
    "name": "Northwind Industrial Supplies Pvt Ltd",
    "address": "Plot 14, Peenya Industrial Area, Bengaluru 560058, Karnataka, India",
    "gstin": "29AABCN1234M1Z5",
    "email": "accounts@northwind-supplies.example",
}

AS_OF = date(2026, 12, 11)

# (invoice_no, customer, customer_contact, po_no, invoice_date, terms_days, lines, tax_pct)
INVOICES = [
    ("INV-2026-0101", "Apex Auto Components", "Ravi Menon", "PO-4411", date(2026, 8, 12), 45,
     [("Hex bolt M10x60 zinc", 5000, 12.50), ("Hex nut M10 zinc", 5000, 4.20)], 18),
    ("INV-2026-0102", "Apex Auto Components", "Ravi Menon", "PO-4419", date(2026, 10, 3), 45,
     [("Flat washer M10", 8000, 1.80)], 18),
    ("INV-2026-0103", "Bluewave Retail", "Sneha Kulkarni", "PO-5102", date(2026, 9, 1), 30,
     [("Shelf bracket 300mm", 1200, 165.00)], 18),
    ("INV-2026-0104", "Bluewave Retail", "Sneha Kulkarni", "PO-5140", date(2026, 10, 20), 30,
     [("Shelf bracket 450mm", 800, 210.00), ("End cap", 800, 22.00)], 18),
    ("INV-2026-0105", "Cauvery Textiles", "M. Sundaram", "PO-3301", date(2026, 7, 5), 60,
     [("Drive belt A-42", 60, 480.00)], 18),
    ("INV-2026-0106", "Cauvery Textiles", "M. Sundaram", "PO-3344", date(2026, 9, 18), 60,
     [("Drive belt B-58", 40, 610.00), ("Pulley 4in", 25, 890.00)], 18),
    ("INV-2026-0107", "Deccan Polymers", "Farah Sheikh", "PO-2210", date(2026, 9, 25), 30,
     [("HDPE granules 25kg", 200, 1450.00)], 18),
    ("INV-2026-0108", "Deccan Polymers", "Farah Sheikh", "PO-2255", date(2026, 11, 2), 30,
     [("HDPE granules 25kg", 150, 1450.00)], 18),
    ("INV-2026-0109", "Everest Electricals", "Anil Joshi", "PO-7712", date(2026, 8, 30), 45,
     [("MCB 32A", 300, 340.00), ("Distribution board 8-way", 40, 2650.00)], 18),
    ("INV-2026-0110", "Everest Electricals", "Anil Joshi", "PO-7788", date(2026, 10, 28), 45,
     [("MCB 63A", 150, 520.00)], 18),
    ("INV-2026-0111", "Falcon Fabricators", "Priya Nair", "PO-6120", date(2026, 6, 15), 30,
     [("MS angle 50x50x6", 3000, 62.00)], 18),
    ("INV-2026-0112", "Falcon Fabricators", "Priya Nair", "PO-6188", date(2026, 10, 8), 30,
     [("MS plate 6mm", 900, 78.50)], 18),
    ("INV-2026-0113", "Ganga Chemicals", "Vikram Rao", "PO-8811", date(2026, 9, 9), 30,
     [("Caustic soda flakes 25kg", 120, 1180.00)], 18),
    ("INV-2026-0114", "Ganga Chemicals", "Vikram Rao", "PO-8845", date(2026, 11, 10), 30,
     [("Soda ash light 25kg", 80, 980.00)], 18),
    ("INV-2026-0115", "Himalaya Hardware", "Tenzin Dorje", "PO-1902", date(2026, 8, 2), 30,
     [("Door hinge SS 4in", 2000, 96.00)], 18),
    ("INV-2026-0116", "Himalaya Hardware", "Tenzin Dorje", "PO-1955", date(2026, 10, 14), 30,
     [("Tower bolt 6in", 1500, 74.00)], 18),
    ("INV-2026-0117", "Indigo Packaging", "Meera Iyer", "PO-3010", date(2026, 9, 30), 45,
     [("Corrugated sheet 3-ply", 4000, 38.00)], 18),
    ("INV-2026-0118", "Indigo Packaging", "Meera Iyer", "PO-3066", date(2026, 11, 6), 45,
     [("Stretch film 500mm", 300, 410.00)], 18),
    ("INV-2026-0119", "Jaya Engineering", "S. Balaji", "PO-4501", date(2026, 7, 22), 30,
     [("Ball bearing 6205", 500, 210.00)], 18),
    ("INV-2026-0120", "Jaya Engineering", "S. Balaji", "PO-4560", date(2026, 10, 25), 30,
     [("Ball bearing 6206", 300, 265.00)], 18),
    ("INV-2026-0121", "Krishna Metals", "Deepak Verma", "PO-5501", date(2026, 9, 12), 60,
     [("GI pipe 1in", 600, 340.00)], 18),
    ("INV-2026-0122", "Lakshmi Traders", "Kavitha R", "PO-6602", date(2026, 10, 1), 30,
     [("Hand tools set", 100, 1250.00)], 18),
]

# Remittance advices. quote_invoice is what the customer wrote on the advice,
# which is not always the invoice the money is for.
PAYMENTS = [
    ("REM-9001", date(2026, 9, 20), "Apex Auto Components", "INV-2026-0101", 92925.00, "NEFT"),
    ("REM-9002", date(2026, 10, 30), "Bluewave Retail", "INV-2026-0103", 200000.00, "RTGS"),
    ("REM-9003", date(2026, 11, 5), "Deccan Polymers", "INV-2026-0107", 150000.00, "NEFT"),
    ("REM-9004", date(2026, 11, 18), "Ganga Chemicals", "INV-2026-0113", 80000.00, "UPI"),
    ("REM-9005", date(2026, 11, 25), "Indigo Packaging", "INV-2026-0117", 179360.00, "RTGS"),
    ("REM-9006", date(2026, 12, 2), "Jaya Engineering", "INV-2026-0119", 50000.00, "NEFT"),
]

# Delivery notes: two invoices were short-shipped.
GRNS = [
    ("GRN-3301", date(2026, 9, 6), "Cauvery Textiles", "PO-3344", "INV-2026-0106",
     [("Drive belt B-58", 40, 40), ("Pulley 4in", 25, 20)]),
    ("GRN-3302", date(2026, 9, 27), "Deccan Polymers", "PO-2210", "INV-2026-0107",
     [("HDPE granules 25kg", 200, 200)]),
    ("GRN-3303", date(2026, 10, 12), "Himalaya Hardware", "PO-1955", "INV-2026-0116",
     [("Tower bolt 6in", 1500, 1500)]),
]

# Customer emails. Each one is a real collections signal.
EMAILS = [
    ("EML-01", date(2026, 11, 12), "M. Sundaram", "Cauvery Textiles",
     "Re: INV-2026-0106",
     "We received only 20 pulleys against the 25 billed on INV-2026-0106. Our GRN-3301 shows 20. "
     "Please raise a credit note for the 5 pulleys before we release payment."),
    ("EML-02", date(2026, 11, 20), "Farah Sheikh", "Deccan Polymers",
     "Re: INV-2026-0108",
     "Your invoice INV-2026-0108 is billed at 1450 per bag but PO-2255 was confirmed at 1380. "
     "We will pay at the PO rate. Send a revised invoice or a credit note for the difference."),
    ("EML-03", date(2026, 10, 2), "Anil Joshi", "Everest Electricals",
     "Payment status INV-2026-0109",
     "We have already paid INV-2026-0109 in full on 30 September. Please check your books, "
     "our remittance went through HDFC RTGS."),
    ("EML-04", date(2026, 12, 1), "S. Balaji", "Jaya Engineering",
     "Re: INV-2026-0119",
     "Part payment of 50,000 released against INV-2026-0119 on 2 December. Balance after we "
     "receive the bearing test certificates."),
    ("EML-05", date(2026, 11, 28), "Tenzin Dorje", "Himalaya Hardware",
     "Damaged stock - INV-2026-0116",
     "12 cartons of tower bolts arrived with bent threads. We are holding 15,000 of the invoice "
     "value until your team inspects. The rest is cleared for payment."),
    ("EML-06", date(2026, 12, 8), "Priya Nair", "Falcon Fabricators",
     "Old balance",
     "On INV-2026-0111, our accounts team has no record of receiving the invoice. Please resend "
     "with the e-way bill. We are not disputing the amount."),
]

# Known-bad invoice pairs: the duplicate invoice nobody noticed yet.
DUPLICATE_PAIR = ("INV-2026-0112", "INV-2026-0111")


def money(x: float) -> str:
    return f"{x:,.2f}"


def invoice_totals(lines, tax_pct):
    sub = sum(q * r for _, q, r in lines)
    tax = sub * tax_pct / 100
    return round(sub, 2), round(tax, 2), round(sub + tax, 2)


def write(path: Path, text: str) -> None:
    path.write_text(text.strip() + "\n", encoding="utf-8")


def build() -> dict:
    DOCS.mkdir(parents=True, exist_ok=True)
    for f in DOCS.glob("*.md"):
        f.unlink()

    po_of = {}
    for inv_no, cust, contact, po_no, inv_date, terms, lines, tax_pct in INVOICES:
        po_of[po_no] = (inv_no, cust, contact, lines, tax_pct)

    # Purchase orders
    for po_no, (inv_no, cust, contact, lines, tax_pct) in po_of.items():
        rows = "\n".join(
            f"| {i+1} | {desc} | {qty} | {money(rate)} | {money(qty*rate)} |"
            for i, (desc, qty, rate) in enumerate(lines)
        )
        write(DOCS / f"{po_no}.md", f"""# Purchase Order {po_no}

**Buyer:** {cust}
**Contact:** {contact}
**Supplier:** {SELLER['name']}
**PO date:** {inv_no and '2026'}
**Payment terms:** As agreed, 30-60 days from invoice date
**Delivery:** Buyer godown, buyer to arrange transport

| # | Description | Qty | Rate (INR) | Amount (INR) |
|---|-------------|-----|-----------|--------------|
{rows}

Prices on this PO are the agreed prices. Any invoice priced above this PO needs a
written price revision before payment.
""")

    # Invoices
    invoice_state = {}
    for inv_no, cust, contact, po_no, inv_date, terms, lines, tax_pct in INVOICES:
        sub, tax, total = invoice_totals(lines, tax_pct)
        due = inv_date + timedelta(days=terms)
        rows = "\n".join(
            f"| {i+1} | {desc} | {qty} | {money(rate)} | {money(qty*rate)} |"
            for i, (desc, qty, rate) in enumerate(lines)
        )
        write(DOCS / f"{inv_no}.md", f"""# Tax Invoice {inv_no}

**Seller:** {SELLER['name']}
{SELLER['address']}
GSTIN {SELLER['gstin']} | {SELLER['email']}

**Buyer:** {cust}
**Buyer contact:** {contact}
**Invoice date:** {inv_date.isoformat()}
**Due date:** {due.isoformat()} (terms {terms} days)
**Buyer PO reference:** {po_no}

| # | Description | Qty | Rate (INR) | Amount (INR) |
|---|-------------|-----|-----------|--------------|
{rows}

Subtotal {money(sub)} | GST @ {tax_pct}% {money(tax)} | **Total {money(total)}**

Payment by NEFT/RTGS to Northwind Industrial Supplies Pvt Ltd, HDFC Bank,
Peenya branch, A/c 50100234567, IFSC HDFC0001234.
""")
        invoice_state[inv_no] = {
            "invoice": inv_no, "customer": cust, "po": po_no, "invoice_date": inv_date.isoformat(),
            "due_date": due.isoformat(), "terms_days": terms, "total": total,
            "paid": 0.0, "dispute_amount": 0.0, "dispute_kind": None, "reason": None,
            "evidence": [f"{inv_no}.md", f"{po_no}.md"],
        }

    # Delivery notes
    for grn_no, gdate, cust, po_no, inv_no, items in GRNS:
        rows = "\n".join(
            f"| {desc} | {ordered} | {received} |"
            for desc, ordered, received in items
        )
        write(DOCS / f"{grn_no}.md", f"""# Goods Receipt Note {grn_no}

**Received by:** {cust}
**Date:** {gdate.isoformat()}
**Against PO:** {po_no}
**Against invoice:** {inv_no}

| Item | Ordered qty | Received qty |
|------|-------------|--------------|
{rows}

Short receipt must be settled by credit note from the supplier.
""")
        st = invoice_state[inv_no]
        st["evidence"].append(f"{grn_no}.md")
        short_value = 0.0
        for desc, ordered, received in items:
            if received < ordered:
                for d, q, r in INVOICES_BY_NO[inv_no][6]:
                    if d == desc:
                        short_value += (ordered - received) * r
        if short_value > 0:
            st["dispute_amount"] = round(short_value * 1.18, 2)
            st["dispute_kind"] = "short delivery"
            st["reason"] = f"GRN {grn_no} shows short receipt; customer withholds that value"

    # Remittance advices
    for rem_no, rdate, cust, quote, amount, mode in PAYMENTS:
        write(DOCS / f"{rem_no}.md", f"""# Remittance Advice {rem_no}

**From:** {cust}
**Date:** {rdate.isoformat()}
**Mode:** {mode}
**Amount:** INR {money(amount)}

Applied against: {quote}

This advice is the buyer's own statement. The seller's bank statement is the
authority on money actually received.
""")

    # Payments: match to the invoice the advice names, except the known misapplied one
    for rem_no, rdate, cust, quote, amount, mode in PAYMENTS:
        target = quote
        if rem_no == "REM-9002":
            target = "INV-2026-0103"
        st = invoice_state[target]
        st["paid"] = round(st["paid"] + amount, 2)
        st["evidence"].append(f"{rem_no}.md")

    # Emails
    for eml_no, edate, sender, cust, subject, body in EMAILS:
        write(DOCS / f"{eml_no}.md", f"""# Email {eml_no}

**From:** {sender}, {cust}
**Date:** {edate.isoformat()}
**Subject:** {subject}

{body}
""")

    # Ground-truth adjustments from emails
    inv = invoice_state
    inv["INV-2026-0108"]["dispute_amount"] = round((1450 - 1380) * 150 * 1.18, 2)
    inv["INV-2026-0108"]["dispute_kind"] = "price above PO"
    inv["INV-2026-0108"]["reason"] = "Invoice priced 1450 vs PO 1380; customer will pay at PO rate"
    inv["INV-2026-0108"]["evidence"].append("EML-02.md")

    inv["INV-2026-0109"]["paid"] = inv["INV-2026-0109"]["total"]
    inv["INV-2026-0109"]["reason"] = "Customer says paid 30 Sep by RTGS; no remittance advice in the file"
    inv["INV-2026-0109"]["evidence"].append("EML-03.md")
    inv["INV-2026-0109"]["unverified_payment"] = True

    inv["INV-2026-0116"]["dispute_amount"] = 15000.0
    inv["INV-2026-0116"]["dispute_kind"] = "damaged goods"
    inv["INV-2026-0116"]["reason"] = "Customer holding 15,000 for damaged cartons pending inspection"
    inv["INV-2026-0116"]["evidence"].append("EML-05.md")

    inv["INV-2026-0111"]["reason"] = "Customer says invoice never received; amount not disputed"
    inv["INV-2026-0111"]["evidence"].append("EML-06.md")
    inv["INV-2026-0111"]["action"] = "resend invoice with e-way bill"

    # Score every invoice
    for st in invoice_state.values():
        outstanding = round(st["total"] - st["paid"], 2)
        st["outstanding"] = outstanding
        if outstanding <= 0.5:
            st["status"] = "paid"
        elif st.get("dispute_amount"):
            st["status"] = "disputed"
        elif 0 < st["paid"] < st["total"]:
            st["status"] = "part paid"
        else:
            st["status"] = "open"
        due = date.fromisoformat(st["due_date"])
        st["days_overdue"] = max(0, (AS_OF - due).days)
        # Priority: disputed money with old age and large value first
        recoverable = outstanding - st.get("dispute_amount", 0)
        if st["status"] == "paid":
            st["priority"] = "closed"
        elif st["days_overdue"] >= 60 and recoverable > 100000:
            st["priority"] = "high"
        elif st["days_overdue"] >= 30:
            st["priority"] = "medium"
        else:
            st["priority"] = "low"
        st["recoverable_now"] = round(recoverable, 2)

    gt = {
        "as_of": AS_OF.isoformat(),
        "currency": "INR",
        "seller": SELLER["name"],
        "invoices": sorted(invoice_state.values(), key=lambda s: s["invoice"]),
        "totals": {
            "invoiced": round(sum(s["total"] for s in invoice_state.values()), 2),
            "received": round(sum(s["paid"] for s in invoice_state.values()), 2),
            "outstanding": round(sum(s["outstanding"] for s in invoice_state.values()), 2),
            "disputed": round(sum(s.get("dispute_amount", 0) for s in invoice_state.values()), 2),
            "recoverable_now": round(sum(s["recoverable_now"] for s in invoice_state.values()), 2),
        },
        "open_questions": [
            "INV-2026-0109: customer claims payment on 30 Sep; no remittance advice in the file, so it cannot be confirmed from documents alone.",
            "INV-2026-0112 may duplicate INV-2026-0111: same customer, same material, no PO of its own.",
        ],
    }
    (PACK / "ground_truth.json").write_text(json.dumps(gt, indent=2) + "\n", encoding="utf-8")
    return gt


INVOICES_BY_NO = {row[0]: row for row in INVOICES}


if __name__ == "__main__":
    gt = build()
    n_docs = len(list(DOCS.glob("*.md")))
    print(f"documents: {n_docs}")
    print(json.dumps(gt["totals"], indent=2))
