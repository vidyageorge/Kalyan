"""
Product detail page (PDP): actions only. Locators from pages.locators.CommonLocators.
"""

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class ProductDetailPage(BasePage):
    """Product detail page (main site or Candere). Uses self.locators for all selectors."""

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)

    @property
    def product_image(self) -> Locator:
        return self.locators.product_image

    @property
    def add_to_cart_button(self) -> Locator:
        return self.locators.add_to_cart_button

    @property
    def cart_icon(self) -> Locator:
        return self.locators.cart_icon

    def has_add_to_cart(self) -> bool:
        return self.add_to_cart_button.count() > 0

    def click_add_to_cart(self) -> None:
        self.add_to_cart_button.click()
        self._page.wait_for_load_state("domcontentloaded")
