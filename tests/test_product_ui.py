"""
Tests 7-8: Add to Cart interaction, Store Locator page.
Additional: Candere cart/wishlist icon visible after landing (demo-stable).
Shop Online -> first item -> add to cart -> verify in list -> remove items (MCP-runnable).
Use test_playwright_record_pause with --headed to open Inspector and use Record.
"""

from typing import Optional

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


@pytest.mark.record
def test_playwright_record_pause(page: Page, home_page_obj: HomePage) -> None:
    """
    Opens Kalyan home, then Shop Online (Candere), then pauses so you can use
    Playwright Inspector Record. Run: pytest tests/test_product_ui.py::test_playwright_record_pause -v --headed
    """
    home_page_obj.goto()
    home_page_obj.maximize_window()
    candere_page = home_page_obj.click_shop_online()
    dismiss_popups_on_page(candere_page, passes=2)
    candere_page.wait_for_timeout(1000)
    candere_page.pause()


@pytest.mark.add_to_cart
@pytest.mark.product
@pytest.mark.smoke
def test_shop_online_first_item_add_to_cart_verify_remove(
    home_page_obj: HomePage,
) -> None:
    """
    Flow starts from Kalyan. Shop Online opens the e-commerce site (Candere) in a popup; Candere
    uses the saved auth from auth.json (see scripts/save_google_login_state.py), so no login
    is required during the test. Then: first product -> Add to Cart -> cart -> verify -> remove -> OK.
    """
    page = home_page_obj.page
    page.goto(BASE_URL.rstrip("/") + "/", wait_until="domcontentloaded", timeout=60000)
    home_page_obj.maximize_window()
    page.wait_for_load_state("domcontentloaded")
    dismiss_popups_on_page(page, passes=2)
    page.wait_for_timeout(2000)

    if "kalyanjewellers" not in page.url.lower():
        pytest.skip(
            "Page is not on Kalyan (got %s). Ensure BASE_URL loads Kalyan first; avoid redirect to Candere."
            % page.url
        )
    shop_online_link = home_page_obj.link_shop_online
    shop_online_link.wait_for(state="visible", timeout=15000)
    shop_online_link.scroll_into_view_if_needed(timeout=5000)
    page.wait_for_timeout(500)

    with page.expect_popup(timeout=15000) as listing_info:
        shop_online_link.click(force=True)
    page1 = listing_info.value
    page1.wait_for_load_state("domcontentloaded")
    dismiss_popups_on_page(page1, passes=2)
    page1.wait_for_timeout(1500)

    first_product_link = CommonLocators(page1).first_product_link_listing
    if first_product_link.count() == 0:
        pytest.skip("No product link on Candere listing")
    first_product_link.wait_for(state="visible", timeout=10000)
    first_product_link.scroll_into_view_if_needed(timeout=5000)

    with page1.expect_popup(timeout=15000) as pdp_info:
        first_product_link.click()
    page2 = pdp_info.value
    page2.wait_for_load_state("domcontentloaded")
    page2.wait_for_timeout(1000)

    expect(page2.locator("h1").first).to_be_visible(timeout=10000)
    product_title = page2.locator("h1").first.text_content() or ""

    add_to_cart_btn = page2.get_by_role("button", name="Add To Cart").or_(
        page2.get_by_role("button", name="shopping_bag_white Add To Cart")
    )
    add_to_cart_btn.click()
    page2.wait_for_timeout(1500)

    page2.goto(CANDERE_URL.rstrip("/") + "/checkout/cart", wait_until="domcontentloaded", timeout=15000)
    page2.wait_for_timeout(1000)

    expect(page2.get_by_text(product_title.strip())).to_be_visible(timeout=10000)

    remove_btn = page2.locator(".action_delete, [class*='wishlist_cart_remove'] .action_delete").first
    remove_btn.click()
    page2.wait_for_timeout(500)
    page2.get_by_role("button", name="OK").click()
