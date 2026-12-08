"""python eval/compare.py baseline agent  → markdown table with 95% bootstrap CIs (1000 resamples)."""
import json, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B, SEED = 1000, 0


def load(system):
    return {r["id"]: r["correct"] for r in map(json.loads, (ROOT / "eval/results" / f"{system}.jsonl").open(encoding="utf-8"))}


def ci(values):
    rng, n = random.Random(SEED), len(values)
    means = sorted(sum(rng.choice(values) for _ in range(n)) / n for _ in range(B))
    return means[int(0.025 * B)], means[int(0.975 * B) - 1]


a_name, b_name = sys.argv[1], sys.argv[2]
a, b = load(a_name), load(b_name)
ids = sorted(set(a) & set(b))
xa, xb = [a[i] for i in ids], [b[i] for i in ids]
diff = [y - x for x, y in zip(xa, xb)]  # paired: resample questions, not systems independently
fixed = sum(1 for x, y in zip(xa, xb) if x == 0 and y == 1)
broken = sum(1 for x, y in zip(xa, xb) if x == 1 and y == 0)

print(f"n = {len(ids)} questions\n")
print("| System | Accuracy | 95% CI |\n|---|---|---|")
for name, xs in ((a_name, xa), (b_name, xb)):
    lo, hi = ci(xs)
    print(f"| {name} | {sum(xs) / len(xs):.2f} | [{lo:.2f}, {hi:.2f}] |")
lo, hi = ci(diff)
print(f"\n| Paired ({b_name} − {a_name}) | Value |\n|---|---|")
print(f"| Fixed (wrong → right) | {fixed} |\n| Broken (right → wrong) | {broken} |")
print(f"| Accuracy diff | {sum(diff) / len(diff):+.2f} |\n| 95% CI of diff | [{lo:+.2f}, {hi:+.2f}] |")
