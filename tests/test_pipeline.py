"""Deterministic checks that need no model and no API key."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "task_packs" / "ar-collections"


def run(script: str, *args: str) -> str:
    return subprocess.run([sys.executable, str(ROOT / "tools" / script), *args],
                          capture_output=True, text=True, check=True).stdout


def test_ledger_matches_answer_key_totals():
    ledger = json.loads(run("extract_ledger.py"))
    truth = json.loads((PACK / "ground_truth.json").read_text(encoding="utf-8"))
    got = round(sum(i["outstanding"] for i in ledger["invoices"]), 2)
    assert got == truth["totals"]["outstanding"], f"{got} != {truth['totals']['outstanding']}"


def test_short_delivery_is_caught_from_the_grn():
    ledger = json.loads(run("extract_ledger.py"))
    by_inv = {i["invoice"]: i for i in ledger["invoices"]}
    assert by_inv["INV-2026-0106"]["short_delivery_value"] == 5251.0
    assert by_inv["INV-2026-0106"]["grns"] == ["GRN-3301"]


def test_remittance_matches_the_invoice_it_names():
    ledger = json.loads(run("extract_ledger.py"))
    by_inv = {i["invoice"]: i for i in ledger["invoices"]}
    assert by_inv["INV-2026-0101"]["received"] == 92925.0
    assert by_inv["INV-2026-0103"]["received"] == 200000.0


def test_every_invoice_has_evidence():
    ledger = json.loads(run("extract_ledger.py"))
    for inv in ledger["invoices"]:
        assert inv["evidence"], inv["invoice"]
        assert all(e.endswith(".md") for e in inv["evidence"])


def test_corpus_is_synthetic_and_complete():
    docs = sorted((PACK / "source_documents").glob("*.md"))
    assert len(docs) == 59
    text = " ".join(d.read_text(encoding="utf-8") for d in docs)
    assert "Pixis" not in text and "Nodstar" not in text and "BolKhata" not in text
