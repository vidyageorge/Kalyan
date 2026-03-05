"""
Tests 7-8: Add to Cart interaction, Store Locator page.
Kalyan loads in clean context; when Shop Online opens Candere, auth is injected (see utils.candere_auth).
Shop Online -> first item -> add to cart -> verify in list -> remove items (MCP-runnable).
"""

import sys
import pytest
from playwright.sync_api import Page, expect

from config import BASE_URL, CANDERE_URL
from pages.base_page import dismiss_popups_on_page
from pages import HomePage, ProductDetailPage
from pages.locators import CommonLocators


@pytest.mark.regression
@pytest.mark.product
def test_candere_necklace_category_loads(home_page_obj: HomePage) -> None:
    """
    Open Candere via Shop Online then navigate to necklace category; assert category content.
    """
    home_page_obj.goto()
    home_page_obj.maximize_window()
    candere_page = home_page_obj.click_shop_online()
    dismiss_popups_on_page(candere_page, passes=2)
    candere_page.goto(CANDERE_URL.rstrip("/") + "/jewellery/necklace.html", wait_until="domcontentloaded", timeout=20000)
    candere_page.wait_for_timeout(800)
    url = candere_page.url.lower()
    assert "candere" in url and ("necklace" in url or "jewellery" in url), "Should be Candere necklace category: " + url
    content = candere_page.content().lower()
    assert "necklace" in content or "jewellery" in content or "product" in content, "Page should show category content"


@pytest.mark.regression
@pytest.mark.product
def test_store_locator_page(home_page_obj: HomePage) -> None:
    """
    Test 8: Click STORE LOCATOR; validate UI (URL or modal content); search for city/store.
    """
    home_page_obj.goto()
    home_page_obj.maximize_window()
    home_page_obj.click_store_locator()
    locators = home_page_obj.locators
    assert locators.is_store_locator_url() or locators.has_map_or_list_content()
    locators.search_store("Mumbai")


@pytest.mark.regression
@pytest.mark.product
def test_candere_cart_or_wishlist_visible_after_landing(home_page_obj: HomePage) -> None:
    """
    Test: After opening Candere via Shop Online, cart or wishlist icon is visible (e-commerce UI present).
    """
    home_page_obj.goto()
    home_page_obj.maximize_window()
    candere_page = home_page_obj.click_shop_online()
    dismiss_popups_on_page(candere_page, passes=2)
    candere_page.wait_for_timeout(800)
    cart = candere_page.locator("[class*='cart'], [aria-label*='cart'], [title*='Cart'], [class*='minicart']").first
    wishlist = candere_page.locator("[class*='wishlist'], [aria-label*='wishlist'], [title*='Wishlist']").first
    cart_ok = cart.count() > 0 and cart.is_visible(timeout=5000)
    wishlist_ok = wishlist.count() > 0 and wishlist.is_visible(timeout=5000)
    assert cart_ok or wishlist_ok, "Candere should show cart or wishlist icon"


@pytest.mark.diagnostic
def test_verify_clean_context_then_kalyan_stays(home_page_obj: HomePage) -> None:
    """
    Diagnostic: confirm context has no cookies at start and that after goto() we stay on Kalyan.
    Run: pytest tests/test_product_ui.py::test_verify_clean_context_then_kalyan_stays -v -s
    If this fails or URL is Candere, something is still loading Candere before we click Shop Online.
    """
    ctx = home_page_obj.page.context
    cookies_before = ctx.cookies()
    candere_cookies_before = [c for c in cookies_before if "candere" in (c.get("domain") or "").lower()]
    print(f"[diagnostic] Cookies in context before goto: {len(cookies_before)} total, {len(candere_cookies_before)} for Candere", file=sys.stderr)
    home_page_obj.goto()
    home_page_obj.page.wait_for_load_state("domcontentloaded")
    home_page_obj.page.wait_for_timeout(2000)
    url_after = home_page_obj.page.url
    print(f"[diagnostic] URL after goto(BASE_URL): {url_after}", file=sys.stderr)
    if "candere" in url_after.lower():
        pytest.fail(
            f"Expected to stay on Kalyan after goto(); got redirect to Candere: {url_after}. "
            "Context may still have Candere cookies, or Kalyan site redirects to Candere."
        )
    assert "kalyan" in url_after.lower(), f"Expected Kalyan URL, got: {url_after}"


@pytest.mark.record
def test_playwright_record_pause(page: Page, home_page_obj: HomePage) -> None:
    """
    Opens Kalyan home, then Shop Online (Candere), then pauses so you can use
    Playwright Inspector Record. Run: pytest tests/test_product_ui.py::test_playwright_record_pause -v --headed
    Skipped when running headless (e.g. CI or -n 4) to avoid goto timeouts.
    """
    import os
    if os.environ.get("PLAYWRIGHT_HEADLESS", "").strip() == "1":
        pytest.skip("Record test intended for headed runs only; skip when PLAYWRIGHT_HEADLESS=1")
    home_page_obj.goto()
    home_page_obj.maximize_window()
    candere_page = home_page_obj.click_shop_online()
    dismiss_popups_on_page(candere_page, passes=2)
    candere_page.wait_for_timeout(1000)


@pytest.mark.add_to_cart
@pytest.mark.product
@pytest.mark.smoke
def test_shop_online_first_item_add_to_cart_verify_remove(home_page_obj: HomePage) -> None:
    """
    Kalyan (clean context) -> Shop Online -> Candere (auth injected when URL is Candere).
    Then first product -> Add to Cart -> cart -> verify item -> remove -> OK.
    """
    home_page_obj.goto()
    home_page_obj.maximize_window()
    candere_page = home_page_obj.click_shop_online()
    dismiss_popups_on_page(candere_page, passes=2)
    candere_page.wait_for_timeout(1000)

    listing_url = CANDERE_URL.rstrip("/") + "/trending/express-delivery.html"
    if "express-delivery" not in candere_page.url and "trending" not in candere_page.url:
        candere_page.goto(listing_url, wait_until="domcontentloaded", timeout=20000)
    candere_page.wait_for_load_state("domcontentloaded")
    dismiss_popups_on_page(candere_page, passes=2)
    candere_page.wait_for_timeout(1500)

    def _is_pdp_url(url: str) -> bool:
        return (
            "candere" in url
            and ".html" in url
            and "trending/" not in url
            and "express-delivery" not in url
        )

    dismiss_popups_on_page(candere_page, passes=1)
    candere_page.wait_for_timeout(800)

    listing_url_before = candere_page.url
    pdp_page = None

    clicked = candere_page.evaluate("""
        () => {
            const skip = (href) => !href || href.includes('trending') || href.includes('jewellery')
                || href.includes('customer') || href.includes('collections') || href.includes('terms')
                || href.includes('privacy') || href.includes('new-arrivals') || href.includes('best-seller');
            const grid = document.querySelector('.product-items, ol.products, [class*="products-grid"], [class*="product-list"]')
                || document.querySelector('main') || document.body;
            const links = grid.querySelectorAll('a[href*=".html"]');
            for (const a of links) {
                const href = (a.getAttribute('href') || '').toLowerCase();
                if (skip(href)) continue;
                if (href.includes('express-delivery')) continue;
                a.scrollIntoView({ block: 'center' });
                a.click();
                return true;
            }
            return false;
        }
    """)
    if not clicked:
        pytest.skip("Could not find first product link on listing")

    candere_page.wait_for_timeout(1500)
    for p in candere_page.context.pages:
        if _is_pdp_url(p.url):
            pdp_page = p
            break
    if pdp_page is None:
        try:
            candere_page.wait_for_url(_is_pdp_url, timeout=12000)
            pdp_page = candere_page
        except Exception:
            pdp_page = candere_page
    pdp_page.wait_for_load_state("domcontentloaded")
    pdp_page.wait_for_timeout(1000)

    expect(pdp_page.locator("h1").first).to_be_visible(timeout=10000)
    product_title = pdp_page.locator("h1").first.text_content() or ""

    add_to_cart_btn = pdp_page.get_by_role("button", name="Add To Cart").or_(
        pdp_page.get_by_role("button", name="shopping_bag_white Add To Cart")
    )
    add_to_cart_btn.click()
    pdp_page.wait_for_timeout(1500)

    pdp_page.goto(CANDERE_URL.rstrip("/") + "/checkout/cart", wait_until="domcontentloaded", timeout=15000)
    pdp_page.wait_for_timeout(1000)

    expect(pdp_page.get_by_text(product_title.strip())).to_be_visible(timeout=10000)

    remove_btn = pdp_page.locator(".action_delete, [class*='wishlist_cart_remove'] .action_delete").first
    remove_btn.click()
    pdp_page.wait_for_timeout(500)
    pdp_page.get_by_role("button", name="OK").click()
