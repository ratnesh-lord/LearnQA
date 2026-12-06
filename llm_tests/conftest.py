import pytest

from llm_app.rag_bot import ShopEaseBot


@pytest.fixture(scope="session")
def bot() -> ShopEaseBot:
    return ShopEaseBot()
