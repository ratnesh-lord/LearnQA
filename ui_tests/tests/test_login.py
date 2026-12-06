import pytest

from ui_tests.config import PASSWORD, STANDARD_USER
from ui_tests.pages.inventory_page import InventoryPage

pytestmark = pytest.mark.ui


def test_valid_login_opens_inventory(login_page, page):
    login_page.login(STANDARD_USER, PASSWORD)
    InventoryPage(page).expect_loaded()


@pytest.mark.parametrize(
    "user, password, expected_error",
    [
        ("locked_out_user", PASSWORD, "Sorry, this user has been locked out."),
        (STANDARD_USER, "wrong_password", "Username and password do not match"),
        ("", PASSWORD, "Username is required"),
        (STANDARD_USER, "", "Password is required"),
    ],
    ids=["locked-user", "wrong-password", "empty-username", "empty-password"],
)
def test_invalid_login_shows_error(login_page, user, password, expected_error):
    login_page.login(user, password)
    login_page.expect_error(expected_error)
