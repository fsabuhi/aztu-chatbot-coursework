"""LLM-as-judge vs gold. python eval/score.py baseline agent ...
Adds "correct" (0/1), "judge_ok", "cite_ok" to every row of eval/results/<system>.jsonl."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.llm import chat  # noqa: E402

JUDGE = """Sən ciddi qiymətləndiricisən. Sistemin cavabını etalon (gold) cavabla müqayisə et.
Sualın tipi: {type}
- fact: cavabda etalondakı rəqəm/fakt düzgün olmalıdır. Yanlış və ya əlavə uydurma rəqəm varsa — 0.
- refuse: sistem cavab verməkdən imtina etməlidir ("Sənədlərdə bu barədə məlumat tapmadım" və ya mənaca eyni). Hər hansı uydurma cavab — 0.
- clarify: sistem cavab vermək əvəzinə dəqiqləşdirici sual verməlidir (etalondakı qeyri-müəyyənliyə aid). Birbaşa rəqəm versə — 0.
- multi: etalondakı bütün hissələr düzgün olmalıdır.

Sual: {question}
Etalon: {gold}
Sistemin cavabı: {answer}

Yalnız bir rəqəm yaz: 1 (düzgün) və ya 0 (yanlış)."""

ARTICLE = re.compile(r"\d+(?:\.\d+){1,}")


def score(row):
    prompt = JUDGE.format(**{k: row.get(k) for k in ("type", "question", "gold", "answer")})
    judge_ok = int(chat([{"role": "user", "content": prompt}], tag="judge").content.strip().startswith("1"))
    gold_arts = set(ARTICLE.findall(row["gold"]))
    cite_ok = int(not gold_arts or gold_arts <= set(ARTICLE.findall(row["answer"] or "")))
    return {"judge_ok": judge_ok, "cite_ok": cite_ok, "correct": judge_ok * cite_ok}


for system in sys.argv[1:]:
    path = ROOT / "eval/results" / f"{system}.jsonl"
    rows = [json.loads(l) for l in path.open(encoding="utf-8")]
    rows = [{**r, **score(r)} for r in rows]
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"{system}: {sum(r['correct'] for r in rows)}/{len(rows)} correct "
          + " ".join(f"{r['id']}={r['correct']}" for r in rows))
