#!/usr/bin/env python3
"""Merge the blackboard snapshots left by per-batch swarm runs into one state file.

The swarm writes blackboard_iter_<n>_post_<n>.json under results/. Batch runs are
short, so each one contributes the entries it managed to extract. This merges them
by (type, normalised content) so the same fact found twice is kept once.

Usage: python tools/merge_blackboards.py results/task_packs/_batches merged_state.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    seen: dict[tuple[str, str], dict] = {}
    files = sorted(src.rglob("blackboard_iter_*_post_*.json"))
    for f in files:
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        for e in data.get("entries", []):
            content = " ".join(str(e.get("content", "")).split())
            key = (str(e.get("type")), content[:400].lower())
            if not content:
                continue
            if key not in seen:
                e["_from"] = f.parent.parent.name
                seen[key] = e
    merged = {
        "entries": list(seen.values()),
        "snapshots": len(files),
        "documents": sorted({d for f in files for d in _docs(f)}),
    }
    Path(dst).write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
    by_type: dict[str, int] = {}
    for e in merged["entries"]:
        by_type[str(e.get("type"))] = by_type.get(str(e.get("type")), 0) + 1
    print(f"snapshots {len(files)} -> {len(merged['entries'])} unique entries")
    print("by type:", by_type)
    return 0


def _docs(f: Path) -> list[str]:
    try:
        return list(json.loads(f.read_text(encoding="utf-8")).get("documents", []))
    except Exception:
        return []


if __name__ == "__main__":
    raise SystemExit(main())
