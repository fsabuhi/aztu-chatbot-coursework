# Labelling guidelines (eval/data/eval.jsonl)

**Who:** one team member who has NOT seen any model outputs. Write gold answers from the official documents only. When the set reaches 40 questions, **freeze it** (commit it and never edit it after seeing results).

**Format:** one JSON object per line:
`{"id": "q06", "question": "...", "gold": "...", "type": "fact|refuse|clarify|multi", "hard": false}`

**Questions:** write them the way a real student would (informal, typos are OK) and in Azerbaijani. Paraphrase; don't copy sentences from the document.

**Gold answers:**
- `fact`: the shortest correct fact plus its article in brackets, e.g. `30 kredit (3.2.2)`. The scorer requires every article number in the gold answer to appear in the system's answer.
- `refuse`: the answer is NOT in the documents. Gold: `İmtina: sənədlərdə yoxdur`. Don't include an article number.
- `clarify`: the answer depends on bachelor/master, full-time/part-time/qiyabi, etc. Gold: `Dəqiqləşdirici sual: <what is ambiguous>`.
- `multi`: needs 2+ articles combined. Gold lists every part with its article, e.g. `30 kredit (3.2.2); maks. 40 (3.2.5)`.

**hard = true** if any of these apply: it needs 2+ articles, the wording differs a lot from the document (so keyword search is likely to miss it), it's a clarify question, or it's a plausible-sounding refuse question (the model will be tempted to guess).

**Target mix (~40):** about 20 fact, 6 refuse, 6 clarify, 8 multi. Make roughly 1/3 of them hard.

**Privacy:** don't use real personal data. If a question needs a name, use an obviously fictional one and mark it, e.g. `Tələbə Nərgiz Testova (uydurma)`.
