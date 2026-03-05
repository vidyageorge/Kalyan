"""
Base page object: actions only. Locators live in pages.locators.
"""

from playwright.sync_api import Page

from pages.locators import POPUP_CLOSE_SELECTORS, CommonLocators
from utils.overlay_handler import close_overlay_if_present


def dismiss_popups_on_page(page: Page, timeout_ms: int = 3000, passes: int = 3) -> None:
    """Close overlay modals using selectors from locators.POPUP_CLOSE_SELECTORS."""
    page.wait_for_timeout(800)
    close_overlay_if_present(page, timeout_ms=timeout_ms)
    for _ in range(passes):
        closed = False
        for selector in POPUP_CLOSE_SELECTORS:
            try:
                loc = page.locator(selector).first
                if loc.count() > 0 and loc.is_visible(timeout=timeout_ms):
                    loc.click(timeout=timeout_ms)
                    page.wait_for_timeout(500)
                    closed = True
                    break
            except Exception:
                continue
        if not closed:
            break


def dismiss_consent_popup(page: Page, timeout_ms: int = 3000) -> None:
    """Dismiss consent/cookie iframe using CommonLocators."""
    locators = CommonLocators(page)
    try:
        frame = locators.consent_frame
        btn = frame.get_by_role("button", name="Accept All").or_(
            frame.get_by_role("button", name="Accept").or_(
                frame.get_by_role("button", name="Allow All").or_(
                    frame.locator("button:has-text('Accept'), a:has-text('Accept')").first
                )
            )
        ).first
        if btn.count() > 0 and btn.is_visible(timeout=timeout_ms):
            btn.click(timeout=timeout_ms)
            page.wait_for_timeout(500)
    except Exception:
        try:
            if locators.nitro_popup_close.count() > 0:
                locators.nitro_popup_close.click(timeout=timeout_ms)
        except Exception:
            pass


class BasePage:
    """Base class for page objects. Actions only; locators from CommonLocators."""

    def __init__(self, page: Page, base_url: str) -> None:
        self._page = page
        self._base_url = base_url.rstrip("/")
        self.locators = CommonLocators(page)

    @property
    def page(self) -> Page:
        return self._page

    @property
    def base_url(self) -> str:
        return self._base_url

    def goto(self, path: str = "", timeout_ms: int = 60000) -> None:
        """Navigate to base_url or base_url + path, then dismiss popups. Uses domcontentloaded for slow networks."""
        url = f"{self._base_url}/{path.lstrip('/')}" if path else self._base_url
        self._page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
        dismiss_popups_on_page(self._page)

    def wait_for_load_state(self, state: str = "domcontentloaded") -> None:
        self._page.wait_for_load_state(state)

    def get_current_url(self) -> str:
        return self._page.url

    def maximize_window(self, width: int = 1920, height: int = 1080) -> None:
        """Set viewport to given size (Playwright has no native maximize; use large viewport)."""
        self._page.set_viewport_size({"width": width, "height": height})

    def wait_until_element_visible(self, selector: str, timeout_ms: int = 5000) -> None:
        self._page.locator(selector).first.wait_for(state="visible", timeout=timeout_ms)

    def is_element_displayed(self, selector: str, timeout_ms: int = 5000) -> bool:
        try:
            return self._page.locator(selector).first.is_visible(timeout=timeout_ms)
        except Exception:
            return False

    def click_button_after_visibility(self, selector: str, timeout_ms: int = 5000) -> None:
        self._page.locator(selector).first.wait_for(state="visible", timeout=timeout_ms)
        self._page.locator(selector).first.click(timeout=timeout_ms)

    def enter_input_text(self, selector: str, value: str, timeout_ms: int = 5000) -> None:
        loc = self._page.locator(selector).first
        loc.wait_for(state="visible", timeout=timeout_ms)
        loc.fill(value, timeout=timeout_ms)
