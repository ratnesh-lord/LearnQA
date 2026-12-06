import pytest
from playwright.sync_api import Page

from ui_tests.pages.inventory_page import InventoryPage
from ui_tests.pages.login_page import LoginPage
from ui_tests.config import PASSWORD, STANDARD_USER


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    return LoginPage(page).open()


@pytest.fixture
def logged_in(page: Page) -> InventoryPage:
    """Start each shopping test already logged in."""
    LoginPage(page).open().login(STANDARD_USER, PASSWORD)
    inventory = InventoryPage(page)
    inventory.expect_loaded()
    return inventory
