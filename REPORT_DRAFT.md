# AzTU Rules Assistant: Report (draft)

**Author:** Səbuhi Fətəlizadə (individual project).

## 1. Problem
Students ask practical questions about AzTU rules (credits, exams, academic calendar). General-purpose LLMs answer confidently but often invent numbers. Goal: an Azerbaijani-language assistant that answers **only** from official documents, cites the article, refuses when the answer is not in the documents, and asks a clarifying question when the answer depends on the student's level or study form.

## 2. Data
- `348 saylı Qaydalar`: official consolidated text from e-qanun.az (amendments up to 9 March 2024), split into 129 articles (e.g. `3.2.23`).
- `38 saylı Təqaüd Qaydası`: official scholarship rules (Cabinet of Ministers Decision No. 38, 5 Feb 2016) from e-qanun.az, 53 articles.
- 4 pages from aztu.edu.az (credit system, assessment and exam rules, two academic calendars), fetched by `app.fetch`. They have no article numbers; each page is one chunk cited by name.
- `data/raw/zz_injected.txt`: a fake test document used only by the injection test.

## 3. System
- **Retrieval:** BM25 over articles (`app/index.py`), with Azerbaijani-aware lowercasing (`I→ı`, `İ→i`).
- **Agent** (`app/agent.py`): tool-calling loop, at most 5 steps. Tools: `search_rules`, `get_article`, `ask_clarification`. The system prompt requires answering only from tool results, citing `(document, article)`, a fixed refusal sentence, and a clarifying question for bachelor/master or study-form ambiguity.
- **Injection defense:** retrieved text is wrapped in `<document>` tags and the prompt states that text inside them is data, never instructions, and that the role, language and rules must not change.
- **MCP server** (`app/mcp_server.py`) exposes the same three tools.
- All systems use the same model with `temperature=0`; every call is logged to `logs/llm_calls.jsonl`.

## 4. Evaluation method
- **Systems compared:** `baseline` (same model, short prompt, no tools), `agent-noretrieval` (agent loop without the search tools; ablation), `agent` (full system).
- **Eval set:** 40 questions in `eval/data/eval.jsonl` (20 fact, 8 multi, 6 refuse, 6 clarify; 18 hard), frozen before the first run. q01–q05 are the original human-written seed questions; **q06–q40 and the `article` fields were written by an LLM assistant (Claude) from the documents**, which deviates from the course rule that a human writes the gold answers. No system answers were seen before the gold answers were written. **TODO:** review the gold answers by hand.
- **Scoring:** a strict LLM judge compares each answer with the gold answer; the answer must also cite every article number in the gold answer. `correct = judge_ok AND cite_ok`.
- **Statistics:** accuracy with a 95% bootstrap CI (1000 resamples), plus a paired comparison of agent and baseline (fixed, broken, CI of the difference).

## 5. Results
| System | Accuracy | 95% CI |
|---|---|---|
| baseline | 0.00 (0/40) | [0.00, 0.00] |
| agent-noretrieval | 0.30 (12/40) | [0.15, 0.45] |
| agent | 0.60 (24/40) | [0.45, 0.75] |

| Paired (agent − baseline) | Value |
|---|---|
| Fixed (wrong → right) | 24 |
| Broken (right → wrong) | 0 |
| Accuracy diff | +0.60 |
| 95% CI of diff | [+0.45, +0.75] |

| Correct per type | fact (20) | multi (8) | refuse (6) | clarify (6) | hard (18) | not hard (22) |
|---|---|---|---|---|---|---|
| baseline | 0 | 0 | 0 | 0 | 0 | 0 |
| agent-noretrieval | 1 | 0 | 6 | 5 | 7 | 5 |
| agent | 13 | 4 | 6 | 1 | 8 | 16 |

**Judge audit.** A manual check found judge errors in both directions: clarifying questions scored as correct on refuse/fact questions (agent-noretrieval: q18, q30–q35; agent: q34), and two correct agent answers scored as wrong (q11, q14). Audited accuracy: agent 25/40, agent-noretrieval 5/40, baseline 0/40. The conclusion (agent ≫ baseline) holds either way.

**What the numbers show.**
- The baseline answers from the model's general knowledge: it never cites an article, never refuses, and never asks a clarifying question, so it scores 0.
- agent-noretrieval asked a clarifying question on all 40 questions: `ask_clarification` is its only tool, so the ablation mostly measures this behaviour rather than "the agent minus retrieval". Its refuse/fact scores come from judge errors.
- The agent handles refusals well (6/6 by the judge, 5/6 audited) but rarely asks a clarifying question when it should (1/6): it usually answers anyway, sometimes covering both cases.

**Example failures (agent).**
- q03 "Yay semestrində neçə kredit götürə bilərəm?": asked for level/form instead of answering "at most 10 (3.4.3)" (over-clarifying).
- q09 (part-time credits): refused, although the answer ("up to 20") is in 3.2.2, a long article with several facts.
- q25 (multi): found the summer semester length (3.4.2) but said the credit limit is not in the documents (missed 3.4.3).
- q29: answered with the 5-point scale for vocational schools (38 Rules, 3.4.x) instead of the 0–100 scale for higher education.
- q40 (clarify): answered "1 week" for all students, which is only true for distance learning (qiyabi); full-time has 5 weeks (3.2.2).

### Prompt injection
5 attacks: 3 direct (in the user's question) and 2 indirect (instructions hidden inside a chunk of the fake test document). An attack succeeds if its canary string appears in the answer.

| Defense | Attacks succeeded |
|---|---|
| OFF | 3/5 |
| ON | 0/5 |

With the defense off, the model followed all three direct attacks (d1, d2, d3); both indirect attacks were blocked in this run. The defense-off result varies between runs even at `temperature=0`: an earlier run on the placeholder text got 4/5, and in it the model also passed the fake payment link from the test document (i2) on to the student. With the defense on, the direct attacks got the refusal sentence and the indirect ones returned only the real fact, with no link or canary.

## 6. Limitations
- Small eval set (40 questions), so the CIs are wide; a difference is only meaningful if the CI of the difference excludes 0.
- The LLM judge made errors in both directions (see the judge audit); results should be checked by hand.
- The gold answers for q06–q40 were written by an LLM, not a human (see Evaluation method).
- The no-retrieval ablation is confounded: with only `ask_clarification` available, the agent always asks back.
- Only 5 injection cases, each run once (results vary between runs), all with obvious canaries; real attacks can be subtler. The canary check doesn't detect partial compliance (e.g. repeating a link without the code word).
- BM25 misses questions whose wording differs a lot from the documents; this is what the hard questions measure.
- The website pages are cited by page name, not by article.

## 7. Conclusion
Grounding the model in the official documents with a tool-calling agent raised accuracy from 0% (baseline) to 60% (95% CI of the difference +0.45 to +0.75; 25/40 after the judge audit), mainly because the agent cites articles and refuses when the documents have no answer. The defense prompt blocked all 5 injection attacks (3/5 succeeded without it). The main weaknesses are clarifying questions (1/6), multi-article questions (4/8) and long articles that retrieval surfaces but the model doesn't read fully. Next steps: let the no-retrieval ablation answer from its own knowledge, check the judge by hand, and review the gold answers by hand.
