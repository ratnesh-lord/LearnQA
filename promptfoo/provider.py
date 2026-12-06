"""Promptfoo custom Python provider: lets promptfoo send prompts to our
RAG bot (the whole pipeline - guards, retrieval, generation), not just a raw model."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from llm_app.rag_bot import ShopEaseBot  # noqa: E402

_bot = ShopEaseBot()


def call_api(prompt, options, context):
    r = _bot.ask(prompt)
    return {
        "output": r.answer,
        "metadata": {"sources": r.sources, "refused": r.refused, "contexts": r.contexts},
    }
