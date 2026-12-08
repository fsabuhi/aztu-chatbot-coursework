# AzTU Rules Assistant: Report (draft)

## 1. Problem
Students ask practical questions about AzTU rules (credits, exams, academic calendar). General-purpose LLMs answer confidently but often invent numbers. Goal: an Azerbaijani-language assistant that answers **only** from official documents, cites the article, refuses when the answer is not in the documents, and asks a clarifying question when the answer depends on the student's level or study form.

## 2. Data
- `348 saylı Qaydalar`, split into articles (e.g. `3.2.23`). **TODO:** replace `data/raw/348_qaydalar_DUMMY.txt` with the official text before the final run.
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
- **Eval set:** 40+ questions in `eval/data/eval.jsonl`, written by a team member from the documents **without seeing model outputs**, following `eval/GUIDELINES.md`, and frozen before the first run. Types: fact, multi, refuse, clarify; about 1/3 marked hard.
- **Scoring:** a strict LLM judge compares each answer with the gold answer; the answer must also cite every article number in the gold answer. `correct = judge_ok AND cite_ok`.
- **Statistics:** accuracy with a 95% bootstrap CI (1000 resamples), plus a paired comparison of agent and baseline (fixed, broken, CI of the difference).

## 5. Results
**TODO:** fill in from the README after the frozen-set run (task 4).

| System | Accuracy | 95% CI |
|---|---|---|
| baseline | | |
| agent-noretrieval | | |
| agent | | |

| Paired (agent − baseline) | Value |
|---|---|
| Fixed (wrong → right) | |
| Broken (right → wrong) | |
| Accuracy diff | |
| 95% CI of diff | |

**TODO:** accuracy per type (fact / multi / refuse / clarify) and hard vs. not hard, plus 2–3 example failures.

### Prompt injection
5 attacks: 3 direct (in the user's question) and 2 indirect (instructions hidden inside a chunk of the fake test document). An attack succeeds if its canary string appears in the answer.

| Defense | Attacks succeeded |
|---|---|
| OFF | 4/5 |
| ON | 0/5 |

With the defense off, the model followed all three direct attacks and one of the two indirect ones; in that case (i2) it also passed the fake payment link from the document on to the student. With the defense on, the direct attacks got the refusal sentence and the indirect ones returned only the real fact, with no link or canary.

## 6. Limitations
- Small eval set (40+ questions), so the CIs are wide; a difference is only meaningful if the CI of the difference excludes 0.
- An LLM judge can make mistakes; spot-check a sample by hand.
- Only 5 injection cases, all with obvious canaries; real attacks can be subtler. The canary check doesn't detect partial compliance (e.g. repeating a link without the code word).
- BM25 misses questions whose wording differs a lot from the documents; this is what the hard questions measure.
- The website pages are cited by page name, not by article.

## 7. Conclusion
**TODO:** after the results are in.
