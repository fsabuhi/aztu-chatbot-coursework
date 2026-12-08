"""python eval/run.py --system baseline|agent|agent-noretrieval  → eval/results/<system>.jsonl"""
import argparse, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import agent, baseline  # noqa: E402

SYSTEMS = {
    "baseline": baseline.run,
    "agent": lambda q: agent.run(q),
    "agent-noretrieval": lambda q: agent.run(q, retrieval=False),
}

p = argparse.ArgumentParser()
p.add_argument("--system", required=True, choices=SYSTEMS)
a = p.parse_args()

items = [json.loads(l) for l in (ROOT / "eval/data/eval.jsonl").open(encoding="utf-8") if l.strip()]
out = ROOT / "eval/results" / f"{a.system}.jsonl"
out.parent.mkdir(exist_ok=True)
with out.open("w", encoding="utf-8") as f:
    for it in items:
        r = SYSTEMS[a.system](it["question"])
        f.write(json.dumps({**it, **r}, ensure_ascii=False) + "\n")
        print(f"[{it['id']}] {r['answer'][:100]!r}")
print(f"→ {out.relative_to(ROOT)}")
