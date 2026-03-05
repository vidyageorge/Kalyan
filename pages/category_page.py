"""
Category/listing page: actions only. Locators from pages.locators.CommonLocators.
"""

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class CategoryPage(BasePage):
    """Product category or listing page. Uses self.locators for all selectors."""

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)

    @property
    def breadcrumb(self) -> Locator:
        return self.locators.breadcrumb

    @property
    def filter_control(self) -> Locator:
        return self.locators.filter_control

    @property
    def product_list_container(self) -> Locator:
        return self.locators.product_list_container

    @property
    def first_product_link(self) -> Locator:
        return self.locators.first_product_link

    def is_category_url(self) -> bool:
        url = self._page.url.lower()
        return "ring" in url or "jewellery" in url or "earring" in url
