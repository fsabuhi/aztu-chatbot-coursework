"""Print an article's source text, for writing gold answers by hand.
Usage: python eval/show_article.py 3.2.23
Needs data/chunks.jsonl (run: python -m app.index). Test files (zz_*) are skipped.
"""
import json, sys
from pathlib import Path

CHUNKS = Path(__file__).resolve().parents[1] / "data" / "chunks.jsonl"

if len(sys.argv) != 2:
    sys.exit("usage: python eval/show_article.py <article>, e.g. 3.2.23")
if not CHUNKS.exists():
    sys.exit(f"{CHUNKS} not found, run: python -m app.index")

art = sys.argv[1].rstrip(".")
hits = [c for c in map(json.loads, CHUNKS.open(encoding="utf-8")) if c["article"] == art and not c["test"]]
if not hits:
    sys.exit(f"article {art} not found")
for c in hits:
    print(f"[{c['doc']}, {c['article']}]\n{c['text']}\n")
