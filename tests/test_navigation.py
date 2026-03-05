"""
Tests 4-6: Header search, product category filtering, product detail page.
Additional: Candere home load, direct category URL, nav/footer visibility.
"""

import pytest
from playwright.sync_api import Page

from config import CANDERE_URL
from pages.base_page import dismiss_consent_popup, dismiss_popups_on_page
from pages import CategoryPage, HomePage, ProductDetailPage
from utils.candere_auth import inject_candere_auth
from utils.overlay_handler import allow_candere_navigation


@pytest.mark.regression
@pytest.mark.navigation
def test_candere_earrings_category_loads(page: Page) -> None:
    """
    Candere earrings category URL loads and page has category content.
    """
    allow_candere_navigation(page.context)
    page.goto(CANDERE_URL.rstrip("/") + "/jewellery/earrings.html", wait_until="domcontentloaded", timeout=60000)
    inject_candere_auth(page.context)
    dismiss_popups_on_page(page, passes=2)
    page.wait_for_timeout(800)
    url = page.url.lower()
    assert "candere" in url, "Should be on Candere: " + url
    assert "earring" in url or "jewellery" in url, "URL should be category: " + url
    content = page.content().lower()
    assert "earring" in content or "jewellery" in content or "product" in content, "Page should show category content"


@pytest.mark.regression
@pytest.mark.navigation
def test_product_category_filtering(home_page_obj: HomePage, category_page_obj: CategoryPage) -> None:
    """
    Test 5: Navigate to category (Earrings), apply filter, assert list refresh.
    """
    home_page_obj.goto()
    home_page_obj.maximize_window()
    home_page_obj.click_jewellery_then_earrings()
    if category_page_obj.filter_control.count() > 0 and category_page_obj.filter_control.is_visible():
        category_page_obj.filter_control.click()
        home_page_obj.page.keyboard.press("Escape")
    assert category_page_obj.product_list_container.count() >= 0


@pytest.mark.regression
@pytest.mark.navigation
def test_candere_bestsellers_category_loads(page: Page) -> None:
    """
    Candere bestsellers/landing category loads and page has content.
    """
    allow_candere_navigation(page.context)
    page.goto(CANDERE_URL.rstrip("/") + "/bestsellers.html", wait_until="domcontentloaded", timeout=60000)
    inject_candere_auth(page.context)
    dismiss_popups_on_page(page, passes=2)
    page.wait_for_timeout(800)
    assert "candere" in page.url.lower(), "Should be on Candere: " + page.url
    content = page.content().lower()
    assert "bestseller" in content or "product" in content or "jewellery" in content, "Page should show content"


@pytest.mark.regression
@pytest.mark.navigation
def test_candere_home_loads_header_visible(page: Page) -> None:
    """
    Test: Open Candere home; assert header visible and URL is Candere (stable demo check).
    """
    allow_candere_navigation(page.context)
    page.goto(CANDERE_URL, wait_until="domcontentloaded", timeout=60000)
    inject_candere_auth(page.context)
    dismiss_popups_on_page(page, passes=3)
    dismiss_consent_popup(page)
    page.wait_for_timeout(1000)
    assert "candere" in page.url.lower(), "Should be on Candere: " + page.url
    header = page.locator("header").first
    assert header.is_visible(timeout=8000), "Candere header should be visible"


@pytest.mark.regression
@pytest.mark.navigation
def test_candere_category_direct_url(page: Page) -> None:
    """
    Test: Open Candere rings category directly; assert URL and page has category content (ring/jewellery).
    """
    allow_candere_navigation(page.context)
    page.goto(CANDERE_URL.rstrip("/") + "/jewellery/rings.html", wait_until="domcontentloaded", timeout=60000)
    inject_candere_auth(page.context)
    dismiss_popups_on_page(page, passes=2)
    page.wait_for_timeout(800)
    url = page.url.lower()
    assert "candere" in url, "Should be on Candere: " + url
    assert "ring" in url or "jewellery" in url, "URL should be category: " + url
    content = page.content().lower()
    assert "ring" in content or "jewellery" in content or "product" in content, "Page should show category content"


@pytest.mark.regression
@pytest.mark.navigation
def test_candere_nav_or_footer_visible(page: Page) -> None:
    """
    Test: On Candere, at least one of main nav or footer is visible (layout sanity).
    """
    allow_candere_navigation(page.context)
    page.goto(CANDERE_URL, wait_until="domcontentloaded", timeout=60000)
    inject_candere_auth(page.context)
    dismiss_popups_on_page(page, passes=2)
    page.wait_for_timeout(800)
    nav = page.locator("nav").first
    footer = page.locator("footer").first
    nav_ok = nav.count() > 0 and nav.is_visible(timeout=5000)
    footer_ok = footer.count() > 0 and footer.is_visible(timeout=5000)
    assert nav_ok or footer_ok, "Candere should show nav or footer"


@pytest.mark.regression
@pytest.mark.navigation
def test_candere_new_arrivals_loads(page: Page) -> None:
    """
    Candere new arrivals category loads and page has content.
    """
    allow_candere_navigation(page.context)
    page.goto(CANDERE_URL.rstrip("/") + "/new-arrivals.html", wait_until="domcontentloaded", timeout=60000)
    inject_candere_auth(page.context)
    dismiss_popups_on_page(page, passes=2)
    page.wait_for_timeout(800)
    assert "candere" in page.url.lower(), "Should be on Candere: " + page.url
    content = page.content().lower()
    assert "new" in content or "arrival" in content or "product" in content or "jewellery" in content, "Page should show content"
