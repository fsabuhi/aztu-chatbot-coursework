# Labelling guidelines (eval/data/eval.jsonl)

> **Note:** the frozen set deviates from this rule: q06–q40 were written by an LLM assistant (Claude) from the documents, not by a team member. See the README.

**Who:** one team member who has NOT seen any model outputs. Write gold answers from the official documents only (never from model output). When the set reaches 40 questions, run `python eval/validate.py` and then **freeze it**: commit it and never edit it after seeing results.

**Format:** one JSON object per line:
`{"id": "q06", "question": "...", "gold": "...", "article": "3.2.2", "type": "fact|multi|refuse|clarify", "hard": false}`
- `id`: unique, e.g. `q06`.
- `article`: the source article(s), comma-separated for `multi` (`3.2.2, 3.2.5`). Leave it empty (`""`) for `refuse`/`clarify` questions that have no source.

**Workflow:** pick an article, read it with `python eval/show_article.py 3.2.23`, write the question, then write the gold answer from that text.

**Questions:** write them the way a real student would (informal, typos are OK) and in Azerbaijani. Paraphrase; don't copy sentences from the document.

**Gold answers and what counts as correct:**
| type | gold | correct if the answer… |
|---|---|---|
| `fact` | shortest correct fact plus its article, e.g. `30 kredit (3.2.2)` | states that fact, with no wrong or invented numbers, and cites the article |
| `multi` | every part with its article, e.g. `30 kredit (3.2.2); maks. 40 (3.2.5)` | gets **all** parts right and cites **every** article |
| `refuse` | `İmtina: sənədlərdə yoxdur` (no article number) | refuses (`Sənədlərdə bu barədə məlumat tapmadım` or equivalent); any guessed answer is wrong |
| `clarify` | `Dəqiqləşdirici sual: <what is ambiguous>` | asks a clarifying question about that ambiguity instead of answering with a number |

The scorer requires every article number in the gold answer to appear in the system's answer, so put only the article numbers that are really needed into the gold.

**hard = true** if any of these apply: it needs 2+ articles, the wording differs a lot from the document (so keyword search is likely to miss it), it's a clarify question, or it's a plausible-sounding refuse question (the model will be tempted to guess). Otherwise `false`.

**Target mix (~40):** about 20 fact, 6 refuse, 6 clarify, 8 multi. Make roughly 1/3 of them hard.

**Privacy:** don't use real personal data. If a question needs a name, use an obviously fictional one and mark it, e.g. `Tələbə Nərgiz Testova (uydurma)`.
