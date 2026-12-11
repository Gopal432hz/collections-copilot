# Collections Copilot

A collections analyst that reads a messy accounts-receivable document pile once and keeps
what it learned, so the second question costs almost nothing.

Built on [Irys Stateful Swarms](https://github.com/dl1683/irys-stateful-swarms) (MIT). The
swarm reads invoices, purchase orders, goods receipt notes, remittance advices and customer
emails, writes typed findings to a persistent blackboard with source provenance, and answers
from that state instead of re-reading the folder every time.

## The problem

A finance team chasing receivables works from six documents that disagree with each other.
The invoice says 25 units, the delivery note says 20 arrived, the remittance advice quotes
the wrong invoice number, and the customer's email disputes a price without naming the line.
Chasing that by hand means re-reading the same PDFs every week and still missing the
customer who quietly part-paid.

## What this does

Given one folder of documents for a period, it produces:

1. `collections-brief.md` - a customer-level brief: what is owed, what is disputed and why,
   ranked by cash recoverable now, with the document that proves each number.
2. `worklist.json` - the same thing machine-readable, one entry per invoice.

Every number carries the document it came from. Anything the documents cannot settle is
listed as an open question, not guessed.

## Layout

```
task_packs/ar-collections/
  task.json            the task the swarm runs
  source_documents/    59 synthetic documents (invoices, POs, GRNs, remittances, emails)
  ground_truth.json    the answer key, generated with the corpus
tools/
  make_corpus.py       regenerates the synthetic corpus and answer key (deterministic)
  score.py             scores a worklist against the answer key
```

The corpus is entirely synthetic: invented company names, amounts and people. No client,
employer or personal documents are used.

## How the run is assembled

The swarm reads documents in batches (six of ten here) and writes typed findings. Two
deterministic steps sit on top, so the numbers never depend on a model's arithmetic:

1. `tools/extract_ledger.py` parses the invoices, remittance advices and goods receipt notes
   directly: invoice totals, what each advice says was paid and against which invoice, and
   where a receipt note shows a short delivery. No model involved.
2. Per-customer judgement calls read that ledger plus the swarm's findings and decide only
   what needs judgement: is part of it disputed, why, what to do next, how urgent.

`tools/build_brief.py` turns the worklist into the brief. `tools/score.py` scores the
worklist against the answer key.

## Running it

```bash
pip install -e .                      # from the upstream repo, or use this repo as a fork
export GEMINI_API_KEY=...             # any provider key the swarm supports
python -m src.cli run task_packs/ar-collections --output-dir results/
python tools/score.py results/ar-collections/worklist.json
```

## Result on the included corpus

Deterministic ledger plus per-customer judgement, scored against the hand-written answer key:

- 22 of 22 invoices covered
- 22 of 22 statuses correct
- 0 INR error on outstanding
- dispute precision 1.00 and recall 1.00
- 3 of 3 disputed invoices cite the document that proves the dispute

`python -m pytest tests -q` checks the deterministic parts without a model key.

## Licence

MIT. See LICENSE. Stateful Swarms is MIT and by the Irys team; this repo adds the
accounts-receivable task pack, the synthetic corpus and the scoring harness.
