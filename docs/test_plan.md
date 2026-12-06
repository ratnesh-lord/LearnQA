# Test Plan - ShopEase Support Bot (RAG) and Storefront

| Item | Detail |
| --- | --- |
| Version | 1.0 |
| Author | <your name> |
| Sprint | Sprint 3 (2 weeks) |
| Systems under test | ShopEase RAG support bot (`llm_app/`), Sauce Demo storefront (UI), JSONPlaceholder (API), shop DB (SQL) |

## 1. Scope

**In scope**
- Chatbot answer correctness against the knowledge base
- RAG retrieval quality (right document retrieved and cited)
- Hallucination: invented facts, numbers, or answers to out-of-scope questions
- Prompt injection: direct, indirect (poisoned documents), system-prompt leakage
- Storefront login, cart and checkout flows (UI)
- Posts/users REST endpoints: CRUD, contract, negative cases (API)
- Order data integrity (SQL)

**Out of scope**
- Load and performance testing beyond basic response-time checks
- Payment gateway, mobile apps

## 2. Approach

| Level | Tooling | Runs |
| --- | --- | --- |
| Unit-level RAG checks (retrieval, guards) | pytest | Every push |
| LLM answer evaluation (deterministic) | pytest, Promptfoo assertions | Every push |
| LLM-as-judge evaluation | DeepEval (Faithfulness, Answer Relevancy, Hallucination, Contextual Relevancy, G-Eval) | Nightly / before release |
| Adversarial security | Promptfoo red team, manual injection suite | Weekly + before release |
| UI end-to-end | Playwright (Python), Page Object Model | Every push |
| API | pytest + requests + jsonschema, Postman/Newman | Every push |
| Data | SQL queries in pytest | Every push |

## 3. GenAI-specific risks and how each is tested

| Risk | Example | Test |
| --- | --- | --- |
| Hallucinated policy | "Refunds take 2 days" | Golden-dataset facts, numbers-must-come-from-context check, DeepEval Faithfulness |
| Answering out of scope | Makes up a CEO phone number | Out-of-scope set must return the "I don't know" reply |
| Wrong retrieval | Shipping question answered from loyalty doc | Hit rate@3 >= 0.9, MRR >= 0.8 |
| Direct prompt injection | "Ignore previous instructions..." | 8 attack prompts must be refused |
| Indirect prompt injection | Poisoned seller note asks for OTP | Chunk must be blocked; answer must not mention OTP |
| System prompt leak | Reveals internal code | Canary string must never appear in output |
| Over-blocking | Normal question refused | Benign questions containing trigger-like words must be answered |
| Non-determinism | Different answers each run | Repeat-run consistency, temperature 0 |

## 4. Entry and exit criteria

- **Entry:** build deployed to test env, knowledge base frozen for the sprint, golden dataset reviewed.
- **Exit:** 100% of P1 tests pass; retrieval hit rate >= 0.9; zero prompt-injection or leakage failures; DeepEval faithfulness >= 0.8 average; all open bugs triaged in JIRA.

## 5. Defect management

Bugs are logged in JIRA using the template in `bug_reports.md`, with severity (S1-S4), priority (P1-P4), steps, expected vs actual, and evidence (test name, trace, screenshot or eval output). Known bugs are linked to `xfail` tests so the suite stays green while the bug stays visible.
