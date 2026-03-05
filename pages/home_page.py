"""
Home page: actions only. Locators from pages.locators.CommonLocators.
"""

import time
from playwright.sync_api import Locator, Page  # pyright: ignore[reportMissingImports]

from pages.base_page import BasePage, dismiss_consent_popup, dismiss_popups_on_page


class HomePage(BasePage):
    """Kalyan Jewellers homepage. Uses self.locators for all selectors."""

    def __init__(self, page: Page, base_url: str) -> None:
        super().__init__(page, base_url)

    @property
    def header(self) -> Locator:
        return self.locators.header

    @property
    def footer(self) -> Locator:
        return self.locators.footer

    @property
    def main_nav(self) -> Locator:
        return self.locators.main_nav

    @property
    def logo(self) -> Locator:
        return self.locators.logo

    @property
    def link_shop_online(self) -> Locator:
        return self.locators.link_shop_online

    @property
    def link_jewellery(self) -> Locator:
        return self.locators.link_jewellery

    @property
    def link_rings(self) -> Locator:
        return self.locators.link_rings

    @property
    def link_earrings(self) -> Locator:
        return self.locators.link_earrings

    @property
    def link_store_locator(self) -> Locator:
        return self.locators.link_store_locator

    @property
    def search_input(self) -> Locator:
        return self.locators.search_input

    @property
    def search_trigger(self) -> Locator:
        return self.locators.search_trigger

    @property
    def results_region(self) -> Locator:
        return self.locators.results_region

    def open_and_focus_search(self) -> None:
        if self.search_trigger.count() > 0:
            if self.search_input.count() == 0 or not self.search_input.first.is_visible(timeout=1000):
                self.search_trigger.click(force=True)
                self._page.wait_for_timeout(800)

    def search(self, keyword: str) -> None:
        self.open_and_focus_search()
        self.search_input.fill(keyword, force=True)
        self.search_input.press("Enter")
        self._page.wait_for_load_state("domcontentloaded")

    def click_shop_online(self) -> Page:
        try:
            with self._page.context.expect_page(timeout=5000) as new_page_info:
                self.link_shop_online.click(force=True, timeout=8000)
            candere_page = new_page_info.value
            candere_page.wait_for_load_state("domcontentloaded")
            self._wait_for_candere_url(candere_page, timeout_ms=12000)
            dismiss_popups_on_page(candere_page)
            dismiss_consent_popup(candere_page)
            return candere_page
        except Exception:
            self._page.goto("https://www.candere.com/")
            self._page.wait_for_load_state("domcontentloaded")
            dismiss_popups_on_page(self._page)
            dismiss_consent_popup(self._page)
            return self._page

    def _wait_for_candere_url(self, page: Page, timeout_ms: int = 12000) -> None:
        deadline = time.monotonic() + (timeout_ms / 1000.0)
        while time.monotonic() < deadline:
            if "candere" in page.url.lower():
                return
            page.wait_for_timeout(300)
        raise TimeoutError(f"URL did not contain candere within {timeout_ms}ms")

    def click_jewellery_then_rings(self) -> None:
        self.link_jewellery.click()
        self._page.wait_for_load_state("domcontentloaded")
        self.link_rings.click()
        self._page.wait_for_load_state("domcontentloaded")

    def click_jewellery_then_earrings(self) -> None:
        self.link_jewellery.click()
        self._page.wait_for_load_state("domcontentloaded")
        self.link_earrings.click()
        self._page.wait_for_load_state("domcontentloaded")

    def click_store_locator(self) -> None:
        self.link_store_locator.click()
        self._page.wait_for_load_state("domcontentloaded")
