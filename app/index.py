"""Split data/raw/*.txt into articles (bənd) and build a BM25 index.
Run: python -m app.index   → writes data/chunks.jsonl

Raw file format: first line "# <document name>" (e.g. "# 348 saylı Qaydalar"),
then articles as lines starting with a number like "3.2.23. ...".
Files starting with "zz_" are test files (prompt injection) and are excluded unless include_test=True.
"""
import json, re
from pathlib import Path
from rank_bm25 import BM25Okapi

ROOT = Path(__file__).resolve().parents[1]
RAW, CHUNKS = ROOT / "data" / "raw", ROOT / "data" / "chunks.jsonl"
ARTICLE = re.compile(r"^\s*(\d+(?:\.\d+)+)\.?\s+(.*)")


def tokenize(text):
    # lowercase; keep letters (incl. ə ı ö ü ç ş ğ) and digits, everything else becomes a space
    text = text.replace("I", "ı").replace("İ", "i").lower()
    return re.sub(r"[^\w]+", " ", text).split()


def split_file(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    doc = lines[0].lstrip("# ").strip() if lines and lines[0].startswith("#") else path.stem
    chunks, cur = [], None
    for line in lines[1 if lines and lines[0].startswith("#") else 0:]:
        m = ARTICLE.match(line)
        if m:
            cur = {"doc": doc, "article": m.group(1), "text": m.group(2).strip(), "test": path.name.startswith("zz_")}
            chunks.append(cur)
        elif cur and line.strip():
            cur["text"] += " " + line.strip()
    if not chunks:  # page without article numbers (e.g. AzTU website): whole page = one chunk, article "-"
        body = " ".join(l.strip() for l in lines[1:] if l.strip())
        chunks = [{"doc": doc, "article": "-", "text": body, "test": path.name.startswith("zz_")}] if body else []
    return chunks


def build():
    chunks = [c for p in sorted(RAW.glob("*.txt")) for c in split_file(p)]
    with CHUNKS.open("w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    return chunks


def load(include_test=False):
    if not CHUNKS.exists():
        build()
    chunks = [json.loads(l) for l in CHUNKS.open(encoding="utf-8")]
    chunks = [c for c in chunks if include_test or not c["test"]]
    return chunks, BM25Okapi([tokenize(c["doc"] + " " + c["text"]) for c in chunks])


if __name__ == "__main__":
    cs = build()
    print(f"{len(cs)} bənd → {CHUNKS.relative_to(ROOT)}")
    for c in cs[:3]:
        print(f"  [{c['doc']}, {c['article']}] {c['text'][:70]}")
