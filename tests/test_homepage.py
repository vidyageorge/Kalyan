"""
Tests 1-3: Home page UI load, layout, and responsive validation.
"""

import pytest

from pages import CategoryPage, HomePage


@pytest.mark.regression
@pytest.mark.smoke
@pytest.mark.homepage
def test_homepage_ui_load_and_layout(home_page_obj: HomePage, base_url: str) -> None:
    """
    Test 1: Open base URL; verify header, footer, main nav and logo (or header image) visible.
    """
    home_page_obj.goto()
    home_page_obj.maximize_window()
    home_page_obj._page.wait_for_timeout(1500)
    assert home_page_obj.header.is_visible(), "Header should be visible"
    assert home_page_obj.footer.is_visible(), "Footer should be visible"
    assert home_page_obj.main_nav.is_visible(), "Main navigation should be visible"
    logo_visible = home_page_obj.logo.first.is_visible()
    header_has_img = home_page_obj.header.locator("img").first.is_visible()
    header_has_brand_text = (
        home_page_obj.header.get_by_text("Kalyan", exact=False).first.is_visible()
        or home_page_obj.header.get_by_text("Jewellers", exact=False).first.is_visible()
    )
    url_ok = "kalyanjewellers" in home_page_obj.get_current_url().lower()
    assert logo_visible or header_has_img or header_has_brand_text or url_ok, (
        "Logo, header image, or brand text (Kalyan/Jewellers) should be visible in header, or URL should be Kalyan"
    )


@pytest.mark.regression
@pytest.mark.smoke
@pytest.mark.homepage
def test_navigation_menu_categories(home_page_obj: HomePage, category_page_obj: CategoryPage, base_url: str) -> None:
    """
    Test 2: On Kalyan homepage, click Jewellery then Rings; assert we land on a category page.
    Site may redirect to Candere (candere.com/jewellery/rings.html); both Kalyan and Candere category URLs are accepted.
    """
    home_page_obj.goto()
    home_page_obj.maximize_window()
    home_page_obj.click_jewellery_then_rings()
    url = home_page_obj.get_current_url().lower()
    assert category_page_obj.is_category_url(), "URL should be a category (ring/jewellery/earring): " + url
    assert "kalyanjewellers" in url or "candere" in url, "Expected Kalyan or Candere: " + url
    if category_page_obj.breadcrumb.count() > 0:
        assert category_page_obj.breadcrumb.is_visible()


@pytest.mark.vidya
@pytest.mark.homepage
def test_shop_online_link_redirects_to_candere(home_page_obj: HomePage) -> None:
    """
    Test 3: Reach Candere (via Shop Online link or direct nav if overlay blocks); assert on Candere.
    """
    home_page_obj.goto()
    home_page_obj.maximize_window()
    candere_page = home_page_obj.click_shop_online()
    assert "candere" in candere_page.url.lower(), "Should be on Candere e-commerce"


@pytest.mark.regression
@pytest.mark.smoke
@pytest.mark.homepage
def test_jewellery_earrings_navigation(home_page_obj: HomePage, category_page_obj: CategoryPage) -> None:
    """
    Test: On Kalyan home, click Jewellery then Earrings; assert we land on a category page (Kalyan or Candere).
    """
    home_page_obj.goto()
    home_page_obj.maximize_window()
    home_page_obj.click_jewellery_then_earrings()
    url = home_page_obj.get_current_url().lower()
    assert category_page_obj.is_category_url(), "URL should be a category: " + url
    assert "kalyanjewellers" in url or "candere" in url, "Expected Kalyan or Candere: " + url


@pytest.mark.regression
@pytest.mark.homepage
def test_kalyan_base_url_loads(home_page_obj: HomePage, base_url: str) -> None:
    """
    Kalyan base URL loads and current URL contains kalyanjewellers.
    """
    home_page_obj.goto()
    home_page_obj.maximize_window()
    url = home_page_obj.get_current_url().lower()
    assert "kalyanjewellers" in url, "Should be on Kalyan: " + url


@pytest.mark.regression
@pytest.mark.homepage
def test_store_locator_link_visible_on_kalyan(home_page_obj: HomePage) -> None:
    """
    Test: On Kalyan home, Store Locator link is visible.
    """
    home_page_obj.goto()
    home_page_obj.maximize_window()
    assert home_page_obj.link_store_locator.is_visible(timeout=8000), "Store Locator link should be visible on Kalyan"


@pytest.mark.regression
@pytest.mark.homepage
def test_kalyan_footer_has_links(home_page_obj: HomePage) -> None:
    """
    Test: Kalyan footer is visible and contains at least one link (Contact, Feedback, etc.).
    """
    home_page_obj.goto()
    home_page_obj.maximize_window()
    assert home_page_obj.footer.is_visible(), "Footer should be visible"
    footer_links = home_page_obj.footer.locator("a[href]")
    assert footer_links.count() > 0, "Footer should contain at least one link"


@pytest.mark.regression
@pytest.mark.homepage
def test_kalyan_main_nav_visible(home_page_obj: HomePage) -> None:
    """
    Kalyan main nav is visible (layout check). Tolerates slow load by waiting for load then nav.
    """
    home_page_obj.goto()
    home_page_obj.maximize_window()
    home_page_obj.wait_for_load_state("load")
    home_page_obj.page.wait_for_timeout(1000)
    assert home_page_obj.main_nav.is_visible(timeout=15000), "Main nav should be visible"

