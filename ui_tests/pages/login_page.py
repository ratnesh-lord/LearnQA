"""Page Object for the Sauce Demo login screen.

A Page Object keeps locators and actions in one place, so when the UI
changes you fix one file instead of every test.
"""
from playwright.sync_api import Page, expect

BASE_URL = "https://www.saucedemo.com"


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.username = page.locator("[data-test='username']")
        self.password = page.locator("[data-test='password']")
        self.login_button = page.locator("[data-test='login-button']")
        self.error = page.locator("[data-test='error']")

    def open(self) -> "LoginPage":
        self.page.goto(BASE_URL)
        return self

    def login(self, user: str, password: str) -> None:
        self.username.fill(user)
        self.password.fill(password)
        self.login_button.click()

    def expect_error(self, text: str) -> None:
        expect(self.error).to_contain_text(text)
