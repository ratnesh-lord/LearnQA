import pytest
from playwright.sync_api import expect

from ui_tests.pages.checkout_page import CartPage, CheckoutPage

pytestmark = pytest.mark.ui


def test_add_two_items_updates_cart_badge(logged_in):
    logged_in.add_to_cart("sauce-labs-backpack")
    logged_in.add_to_cart("sauce-labs-bike-light")
    expect(logged_in.cart_badge).to_have_text("2")


def test_sort_price_low_to_high(logged_in):
    logged_in.sort_by("lohi")
    prices = logged_in.price_values()
    assert prices == sorted(prices), f"Prices not ascending: {prices}"


def test_checkout_end_to_end(logged_in, page):
    logged_in.add_to_cart("sauce-labs-backpack")
    logged_in.open_cart()

    cart = CartPage(page)
    expect(cart.items).to_have_count(1)
    cart.checkout()

    checkout = CheckoutPage(page)
    checkout.fill_details("Asha", "Rao", "560001")
    checkout.finish()
    checkout.expect_order_complete()


def test_checkout_requires_postal_code(logged_in, page):
    logged_in.add_to_cart("sauce-labs-backpack")
    logged_in.open_cart()
    CartPage(page).checkout()

    checkout = CheckoutPage(page)
    checkout.fill_details("Asha", "Rao", "")
    expect(checkout.error).to_contain_text("Postal Code is required")
