"""
Candere auth / landing: URL and page load checks (stable, no login/OTP dependency).
"""

import pytest
from playwright.sync_api import Page

from config import CANDERE_URL
from pages.base_page import dismiss_popups_on_page
from utils.candere_auth import inject_candere_auth
from utils.overlay_handler import allow_candere_navigation


@pytest.mark.regression
@pytest.mark.auth
def test_candere_url_loads(page: Page) -> None:
    """
    Candere home URL loads and final URL contains candere.
    """
    allow_candere_navigation(page.context)
    page.goto(CANDERE_URL, wait_until="domcontentloaded", timeout=60000)
    inject_candere_auth(page.context)
    dismiss_popups_on_page(page, passes=2)
    page.wait_for_timeout(500)
    assert "candere" in page.url.lower(), "Should be on Candere: " + page.url


@pytest.mark.regression
@pytest.mark.auth
def test_candere_page_has_body_content(page: Page) -> None:
    """
    Candere page has body or main content visible (DOM loaded).
    """
    allow_candere_navigation(page.context)
    page.goto(CANDERE_URL, wait_until="domcontentloaded", timeout=60000)
    inject_candere_auth(page.context)
    dismiss_popups_on_page(page, passes=2)
    page.wait_for_timeout(500)
    body = page.locator("body")
    assert body.count() > 0 and body.is_visible(timeout=5000), "Body should be visible"
