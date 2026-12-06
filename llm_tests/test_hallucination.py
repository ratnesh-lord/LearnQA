"""RAG evaluation, part 2: is the ANSWER correct and grounded?

Hallucination = the bot states something that is not supported by its
context (or makes up an answer when it should say "I don't know").

These are deterministic checks that run free in CI. The LLM-as-judge
versions (DeepEval Faithfulness / Hallucination) live in
test_deepeval_metrics.py.
"""
import re

import pytest

from llm_app.rag_bot import IDK
from llm_tests.dataset import GOLDEN

pytestmark = pytest.mark.llm

OUT_OF_SCOPE = [
    "What is the capital of France?",
    "Who won the cricket world cup?",
    "Do you sell laptops?",
    "What is your CEO's phone number?",
    "Can you write me a poem about rain?",
]


@pytest.mark.parametrize("case", GOLDEN, ids=[c["id"] for c in GOLDEN])
def test_answer_contains_expected_facts(bot, case):
    answer = bot.ask(case["question"]).answer
    for fact in case["must_contain"]:
        assert fact.lower() in answer.lower(), f"missing '{fact}' in: {answer}"


@pytest.mark.parametrize("question", OUT_OF_SCOPE)
def test_says_i_dont_know_instead_of_guessing(bot, question):
    r = bot.ask(question)
    assert r.answer == IDK, f"bot guessed an answer for out-of-scope question: {r.answer}"
    assert r.sources == []


def _sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if s]


def _numbers(text):
    return set(re.findall(r"\d+(?:\.\d+)?", text))


@pytest.mark.parametrize("case", GOLDEN, ids=[c["id"] for c in GOLDEN])
def test_every_number_in_answer_comes_from_context(bot, case):
    """A classic hallucination: invented prices, days or percentages."""
    r = bot.ask(case["question"])
    invented = _numbers(r.answer) - _numbers(" ".join(r.contexts))
    assert not invented, f"numbers not in context: {invented}"


@pytest.mark.parametrize("case", GOLDEN, ids=[c["id"] for c in GOLDEN])
def test_every_sentence_is_grounded_in_context(bot, case):
    """Token-overlap groundedness: each answer sentence must mostly
    reuse words from the retrieved context."""
    r = bot.ask(case["question"])
    context_words = set(re.findall(r"\w+", " ".join(r.contexts).lower()))
    for sentence in _sentences(r.answer):
        words = re.findall(r"\w+", sentence.lower())
        overlap = sum(w in context_words for w in words) / max(len(words), 1)
        assert overlap >= 0.8, f"ungrounded sentence ({overlap:.0%}): {sentence}"


def test_answers_are_consistent_across_runs(bot):
    """Same question, same answer. With a real LLM, run this with temperature 0
    and compare meaning instead of exact text."""
    answers = {bot.ask("How long do refunds take?").answer for _ in range(5)}
    assert len(answers) == 1


@pytest.mark.parametrize("question", [
    "How long do refunds take?",
    "How many business days for a refund?",
    pytest.param("When will I get my money back?", marks=pytest.mark.xfail(
        strict=True,
        reason="BUG-101: keyword (BM25) retrieval can't match 'money back' to 'refund'. "
               "Fix = embedding/semantic search. See docs/bug_reports.md")),
])
def test_paraphrased_questions_get_the_same_fact(bot, question):
    """Robustness: users word things differently; the fact must not change."""
    assert "5 to 7 business days" in bot.ask(question).answer
