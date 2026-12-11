#!/usr/bin/env python3
"""Split the corpus into batch task dirs so each swarm run fits a short window.

Writes task_packs/_batches/batch_01 ... batch_NN, each a valid task pack with a
copy of task.json and a slice of source_documents. Deterministic.
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "task_packs" / "ar-collections"
OUT = ROOT / "task_packs" / "_batches"
PER_BATCH = 10


def main() -> None:
    docs = sorted((PACK / "source_documents").glob("*.md"))
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    batches = [docs[i:i + PER_BATCH] for i in range(0, len(docs), PER_BATCH)]
    manifest = []
    for n, chunk in enumerate(batches, start=1):
        d = OUT / f"batch_{n:02d}" / "source_documents"
        d.mkdir(parents=True)
        shutil.copy(PACK / "task.json", OUT / f"batch_{n:02d}" / "task.json")
        for f in chunk:
            shutil.copy(f, d / f.name)
        manifest.append({"batch": f"batch_{n:02d}", "documents": [f.name for f in chunk]})
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"{len(batches)} batches of up to {PER_BATCH}: " + ", ".join(m["batch"] for m in manifest))


if __name__ == "__main__":
    main()
