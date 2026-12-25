#!/usr/bin/env python3
"""Search the curated bilingual results, or the original Markdown inventory, offline."""
from argparse import ArgumentParser
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
p = ArgumentParser(description=__doc__)
p.add_argument("query", nargs="+", help="Terms (all must match; Unicode case-insensitive)")
p.add_argument("--archive", action="store_true", help="Search historical Markdown paths/headings instead")
p.add_argument("--json", action="store_true", help="Return JSON records")
p.add_argument("--limit", type=int, default=20)
a = p.parse_args()
if a.limit < 1:
    p.error("--limit must be positive")
tokens = " ".join(a.query).casefold().split()
if a.archive:
    with (ROOT / "catalog/archive-documents.tsv").open(encoding="utf-8", newline="") as fh:
        entries = [dict(r, path="archive/competition/" + r["original_path"]) for r in csv.DictReader(fh, delimiter="\t")]
else:
    with (ROOT / "catalog/results.jsonl").open(encoding="utf-8") as fh:
        entries = [json.loads(line) for line in fh if line.strip()]
matches = []
for r in entries:
    title = (r.get("title","") + " " + r.get("zh","")).casefold()
    haystack = " ".join(str(r.get(k, "")) for k in ("title","zh","path","terms","summary","field","kind")).casefold()
    if all(t in haystack for t in tokens):
        matches.append((sum(t in title for t in tokens), r))
matches.sort(key=lambda m: (-m[0], m[1]["path"]))
out = [r for _, r in matches[:a.limit]]
if a.json:
    print(json.dumps(out, ensure_ascii=False, indent=2))
else:
    for r in out:
        print(f"{r.get('title','')} / {r.get('zh','')}\n  {r['path']}")
        if r.get("summary"): print("  " + r["summary"])
    if not out: print("No matching records. Try shorter terms or --archive.")
sys.exit(0)
