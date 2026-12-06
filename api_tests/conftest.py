import pytest

from api_tests.client import ApiClient


@pytest.fixture(scope="session")
def api() -> ApiClient:
    return ApiClient()
