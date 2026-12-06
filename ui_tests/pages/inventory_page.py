from playwright.sync_api import Page, expect


class InventoryPage:
    def __init__(self, page: Page):
        self.page = page
        self.title = page.locator("[data-test='title']")
        self.items = page.locator("[data-test='inventory-item']")
        self.prices = page.locator("[data-test='inventory-item-price']")
        self.sort_select = page.locator("[data-test='product-sort-container']")
        self.cart_badge = page.locator("[data-test='shopping-cart-badge']")
        self.cart_link = page.locator("[data-test='shopping-cart-link']")

    def expect_loaded(self) -> None:
        expect(self.page).to_have_url("https://www.saucedemo.com/inventory.html")
        expect(self.title).to_have_text("Products")

    def add_to_cart(self, product_slug: str) -> None:
        # product_slug example: "sauce-labs-backpack"
        self.page.locator(f"[data-test='add-to-cart-{product_slug}']").click()

    def sort_by(self, option_value: str) -> None:
        # values: az, za, lohi, hilo
        self.sort_select.select_option(option_value)

    def price_values(self) -> list[float]:
        return [float(p.replace("$", "")) for p in self.prices.all_inner_texts()]

    def open_cart(self) -> None:
        self.cart_link.click()
