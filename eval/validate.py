"""Check eval/data/eval.jsonl: schema, unique ids, counts per type, at least 40 lines.
Usage: python eval/validate.py [path]
"""
import json, sys
from collections import Counter
from pathlib import Path

PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "data" / "eval.jsonl"
KEYS = {"id": str, "question": str, "gold": str, "article": str, "type": str, "hard": bool}
TYPES = ("fact", "multi", "refuse", "clarify")
MIN = 40

errors, ids, types, hard = [], Counter(), Counter(), 0
lines = [l for l in PATH.read_text(encoding="utf-8").splitlines() if l.strip()]
for n, line in enumerate(lines, 1):
    try:
        row = json.loads(line)
    except json.JSONDecodeError as e:
        errors.append(f"line {n}: bad JSON ({e})")
        continue
    for k, t in KEYS.items():
        if k not in row:
            errors.append(f"line {n}: missing '{k}'")
        elif not isinstance(row[k], t):
            errors.append(f"line {n}: '{k}' must be {t.__name__}")
        elif t is str and k != "article" and not row[k].strip():
            errors.append(f"line {n}: '{k}' is empty")
    for k in row.keys() - KEYS.keys():
        errors.append(f"line {n}: unknown key '{k}'")
    if row.get("type") not in TYPES:
        errors.append(f"line {n}: type must be one of {'|'.join(TYPES)}")
    elif row["type"] in ("fact", "multi") and isinstance(row.get("article"), str) and not row["article"].strip():
        errors.append(f"line {n}: {row['type']} needs 'article'")
    ids[row.get("id")] += 1
    types[row.get("type")] += 1
    hard += row.get("hard") is True

errors += [f"duplicate id '{i}' ({c}x)" for i, c in ids.items() if c > 1]
if len(lines) < MIN:
    errors.append(f"only {len(lines)} lines, need at least {MIN}")

print(f"{PATH.name}: {len(lines)} lines, hard={hard}")
for t in TYPES:
    print(f"  {t:8} {types[t]}")
for e in errors:
    print("ERROR", e)
sys.exit(1 if errors else 0)
