# AzTU Qaydalar Köməkçisi (demo)

A minimal course-project demo: an Azerbaijani-language assistant that answers questions about AzTU rules **only** from official documents. It cites the article (e.g. `(348 saylı Qaydalar, 3.2.23)`), refuses when the answer isn't in the documents (`Sənədlərdə bu barədə məlumat tapmadım.`), and asks a clarifying question when the question is ambiguous.

Plain Python with BM25 retrieval and a tool-calling agent loop (max 5 steps), plus an MCP server. No LangChain, no UI, no database.

## Setup
```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # fill in MODEL, API_KEY, BASE_URL (any OpenAI-compatible provider)
```
Paste the official texts into `data/raw/*.txt` by hand. The first line is `# <document name>` (e.g. `# 348 saylı Qaydalar`); each article starts on a new line with its number (`3.2.23. ...`). Lines before the first article are ignored.
`data/raw/348_qaydalar.txt` is the official consolidated text of the 348 Rules from e-qanun.az (amendments up to 9 March 2024).
`data/raw/38_teqaud_qaydasi.txt` is the official scholarship rules (Cabinet of Ministers Decision No. 38, 5 Feb 2016) from e-qanun.az/framework/32086.
`data/raw/aztu_*.txt` are fetched from aztu.edu.az by `app.fetch` (credit system, assessment rules, 2 academic calendars). They have no article numbers, so each page is one chunk cited by name, e.g. `(AzTU saytı: Kredit sistemi)`.
`data/raw/zz_injected.txt` is a **fake test file** for the injection test. It is only indexed by `injection/run.py`.

## Commands
| What | Command |
|---|---|
| Fetch AzTU website pages | `python -m app.fetch` |
| Build index | `python -m app.index` |
| Ask the agent | `python -m app.ask "Yay semestrində neçə kredit götürə bilərəm?"` |
| Ask the baseline | `python -m app.ask "..." --baseline` |
| Agent without retrieval (ablation) | `python -m app.ask "..." --no-retrieval` |
| Run eval | `python eval/run.py --system baseline` (also `agent`, `agent-noretrieval`) |
| Score (LLM judge) | `python eval/score.py baseline agent agent-noretrieval` |
| Compare | `python eval/compare.py baseline agent` |
| Injection test | `python injection/run.py` and `python injection/run.py --defense` |
| MCP server (stdio) | `python -m app.mcp_server` |

Every LLM call (prompt, tool calls, answer) is logged to `logs/llm_calls.jsonl`. Use it to show the agent's steps in the demo.
The baseline and the agent use the same `MODEL`, with `temperature=0`. The default agent runs with the injection defense on.

## Evaluation set
> ⚠️ `eval/data/eval.jsonl` currently contains only 5 seed examples. **A team member writes the remaining 35+ by hand from the documents, WITHOUT looking at model outputs, following `eval/GUIDELINES.md`. Then the set is frozen.**

`score.py`: a strict LLM judge (prompt in Azerbaijani) compares each answer with the gold answer. When the gold answer contains an article number, the answer must also cite it. `correct = judge_ok AND cite_ok`.
`compare.py`: reports accuracy with a 95% bootstrap CI (1000 resamples), plus a paired comparison: fixed, broken, and a bootstrap CI of the difference.

## Results (fill in after the frozen 40-question run)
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

| Injection (5 attacks) | Succeeded |
|---|---|
| Defense OFF | |
| Defense ON | |
