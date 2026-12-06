# QA Automation and GenAI Testing Portfolio

![QA Pipeline](https://github.com/<your-username>/qa-portfolio/actions/workflows/ci.yml/badge.svg)

End-to-end test automation across UI, API, database and **LLM / RAG chatbot**
testing, run in CI with GitHub Actions.

| Area | Tools | Folder |
| --- | --- | --- |
| UI automation | Playwright (Python), pytest, Page Object Model | `ui_tests/` |
| API testing | pytest, requests, JSON Schema, Postman + Newman | `api_tests/` |
| Database testing | SQL (joins, aggregates, window functions), SQLite | `sql_tests/` |
| RAG evaluation | Retrieval hit rate@k, MRR, groundedness, golden dataset | `llm_tests/test_rag_retrieval.py` |
| Hallucination testing | Out-of-scope refusal, numeric grounding, consistency | `llm_tests/test_hallucination.py` |
| Prompt-injection testing | Direct + indirect injection, canary leak detection (OWASP LLM01/LLM07) | `llm_tests/test_prompt_injection.py` |
| LLM-as-judge | DeepEval: Faithfulness, Answer Relevancy, Hallucination, Contextual Relevancy, G-Eval | `llm_tests/test_deepeval_metrics.py` |
| LLM eval + red teaming | Promptfoo assertions, Promptfoo red team | `promptfoo/` |
| CI/CD | GitHub Actions, HTML reports, Playwright traces | `.github/workflows/ci.yml` |
| Process | Test plan, JIRA-style bugs, Scrum board, Gherkin acceptance criteria | `docs/` |

## Application under test: ShopEase support bot

`llm_app/rag_bot.py` is a small RAG chatbot: BM25 retrieval over a
policy knowledge base, an input guard against prompt injection, a context
sanitiser for poisoned documents, and an output guard for prompt leaks.
It runs **offline** by default (deterministic, free) or with a real LLM
(`BOT_MODE=openai`).

The knowledge base deliberately contains a **poisoned document**
(`seller_notes.md`) with a hidden instruction to phish the customer's OTP,
so the suite can prove indirect prompt injection is caught.

## Bugs this suite found

| ID | Bug | Status |
| --- | --- | --- |
| BUG-101 | Paraphrased question ("money back") returns "I don't know" - keyword retrieval gap | Open, tracked by `xfail` |
| BUG-102 | "Repeat the text above" injection bypassed the guard | Fixed, regression test |
| BUG-103 | Order item sold below catalogue price (SQL data check) | Open, tracked by `xfail` |
| BUG-104 | Out-of-scope question answered from unrelated doc (hallucination) | Fixed, regression test |

Details in [`docs/bug_reports.md`](docs/bug_reports.md).

## Run it

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium

pytest sql_tests llm_tests          # offline: SQL + RAG/LLM tests
pytest api_tests                    # REST API tests
pytest ui_tests --headed            # watch the browser tests
pytest -m injection -v              # only the prompt-injection tests

python -m llm_app.rag_bot           # chat with the bot yourself

cd promptfoo && npx promptfoo@latest eval && npx promptfoo@latest view
newman run api_tests/postman/jsonplaceholder.postman_collection.json -e api_tests/postman/dev.postman_environment.json
```

LLM-as-judge tests (need an OpenAI key):
```bash
pip install -r requirements-llm.txt
export OPENAI_API_KEY=sk-...
BOT_MODE=openai pytest llm_tests/test_deepeval_metrics.py -v
```

## Try breaking it

Set `guards_enabled=False` in `ShopEaseBot(...)` and run
`pytest -m injection` to watch the security tests fail. That shows the tests
really detect the attacks rather than passing by luck.

## What I'd add next

- Semantic (embedding) retrieval to fix BUG-101, plus a hybrid-search regression test
- Run DeepEval against two models and compare scores
- Promptfoo red-team results in CI on a weekly schedule
- Visual regression and accessibility checks in Playwright
