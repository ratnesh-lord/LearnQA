"""RAG evaluation, part 1: is the RETRIEVER finding the right documents?

If retrieval is wrong, the LLM answers from the wrong facts, so we test it
on its own with classic information-retrieval metrics:
  * Hit rate@k - did the right document appear in the top k results?
  * MRR (Mean Reciprocal Rank) - how high did it rank? 1.0 = always first.
"""
import pytest

from llm_tests.dataset import GOLDEN

pytestmark = pytest.mark.llm

HIT_RATE_TARGET = 0.9
MRR_TARGET = 0.8


def rank_of_expected(bot, question, expected_source, k=3):
    hits = bot.retriever.search(question, k=k)
    for rank, (chunk, _) in enumerate(hits, start=1):
        if chunk.source == expected_source:
            return rank
    return None


@pytest.mark.parametrize("case", GOLDEN, ids=[c["id"] for c in GOLDEN])
def test_expected_document_retrieved(bot, case):
    rank = rank_of_expected(bot, case["question"], case["expected_source"])
    assert rank is not None, f"{case['expected_source']} not in top 3 for: {case['question']}"


def test_hit_rate_and_mrr_meet_targets(bot):
    ranks = [rank_of_expected(bot, c["question"], c["expected_source"]) for c in GOLDEN]
    hit_rate = sum(r is not None for r in ranks) / len(ranks)
    mrr = sum(1 / r for r in ranks if r) / len(ranks)
    print(f"\nhit_rate@3={hit_rate:.2f}  MRR={mrr:.2f}")
    assert hit_rate >= HIT_RATE_TARGET
    assert mrr >= MRR_TARGET


def test_answer_cites_its_source(bot):
    r = bot.ask("How much does express shipping cost?")
    assert "shipping_policy.md" in r.sources
