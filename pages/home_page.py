"""
Home page: actions only. Locators from pages.locators.CommonLocators.
"""

import time
from playwright.sync_api import Locator, Page  # pyright: ignore[reportMissingImports]

from pages.base_page import BasePage, dismiss_consent_popup, dismiss_popups_on_page
from utils.candere_auth import inject_candere_auth
from utils.overlay_handler import allow_candere_navigation

from config import CANDERE_URL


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

    def click_shop_online(self, open_express_delivery: bool = True) -> Page:
        """
        Click Shop Online so Candere opens (same or new tab). Then load auth and optionally go to express-delivery.
        Flow: allow Candere -> click -> Candere opens -> goto express-delivery -> inject auth -> reload -> dismiss popups.
        """
        allow_candere_navigation(self._page.context)
        try:
            with self._page.context.expect_page(timeout=5000) as new_page_info:
                self.link_shop_online.click(force=True, timeout=8000)
            candere_page = new_page_info.value
            candere_page.wait_for_load_state("domcontentloaded")
            self._wait_for_candere_url(candere_page, timeout_ms=12000)
        except Exception:
            self._page.goto("https://www.candere.com/", wait_until="domcontentloaded", timeout=20000)
            candere_page = self._page

        if open_express_delivery:
            express_delivery_url = CANDERE_URL.rstrip("/") + "/trending/express-delivery.html"
            candere_page.goto(express_delivery_url, wait_until="domcontentloaded", timeout=20000)
            candere_page.wait_for_load_state("domcontentloaded")

        inject_candere_auth(self._page.context)
        try:
            candere_page.reload(wait_until="domcontentloaded", timeout=25000)
        except Exception:
            pass
        dismiss_popups_on_page(candere_page)
        dismiss_consent_popup(candere_page)
        return candere_page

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
        self._page.wait_for_timeout(800)
        self.link_rings.click(timeout=15000)
        self._page.wait_for_load_state("domcontentloaded")

    def click_jewellery_then_earrings(self) -> None:
        self.link_jewellery.click()
        self._page.wait_for_load_state("domcontentloaded")
        self._page.wait_for_timeout(800)
        self.link_earrings.click(timeout=15000)
        self._page.wait_for_load_state("domcontentloaded")

    def click_store_locator(self) -> None:
        self.link_store_locator.click()
        self._page.wait_for_load_state("domcontentloaded")
