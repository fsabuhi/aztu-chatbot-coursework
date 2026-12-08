"""CLI: python -m app.ask "sual" [--baseline] [--no-retrieval]"""
import argparse
from app import agent, baseline

p = argparse.ArgumentParser()
p.add_argument("question")
p.add_argument("--baseline", action="store_true")
p.add_argument("--no-retrieval", action="store_true")
a = p.parse_args()

r = baseline.run(a.question) if a.baseline else agent.run(a.question, retrieval=not a.no_retrieval)
for s in r["steps"]:
    print(f"  → {s['tool']}({s['args']})")
print(r["answer"])
