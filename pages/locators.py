"""
Common locators for Kalyan Jewellers and Candere. Single place for selectors and dynamic locator helpers.
Pattern: static locators as properties; dynamic locators via methods that take a value and return a Locator.
"""

import re
from typing import Tuple

from playwright.sync_api import Locator, Page

# Popup close selectors for dismiss_popups_on_page (base_page actions use this)
POPUP_CLOSE_SELECTORS: Tuple[str, ...] = (
    "#cross-btn",
    ".sc_wrapper button[type='button'], .signup-screen button#cross-btn",
    "[class*='modal'] button[class*='close'], [class*='modal'] .close",
    "[class*='popup'] button[class*='close'], [class*='popup'] .close",
    "button[aria-label*='close' i], button[aria-label*='dismiss' i]",
    "[class*='overlay'] button:has(svg), [class*='dialog'] button:first-of-type",
    ".modal-header button, .popup-close, [data-dismiss='modal']",
    "div[role='dialog'] button:first-of-type",
    "button:has-text('×'), button:has-text('x')",
    "[class*='modal'] a[class*='close'], [class*='popup'] a[class*='close']",
)


class CommonLocators:
    """
    Centralized locators for shared UI elements. Pass page in constructor; use properties for static
    elements and methods for value-dependent locators (e.g. get_text_locator("India")).
    """

    def __init__(self, page: Page) -> None:
        self._page = page

    @property
    def page(self) -> Page:
        return self._page

    # ---- Layout (Kalyan / Candere) ----
    @property
    def header(self) -> Locator:
        return self._page.locator("header").first

    @property
    def footer(self) -> Locator:
        return self._page.locator("footer").first

    @property
    def main_nav(self) -> Locator:
        return self._page.locator("nav").first

    @property
    def logo(self) -> Locator:
        return self._page.get_by_alt_text("Kalyan Jewellers").or_(
            self._page.get_by_alt_text("Kalyan").or_(
                self._page.locator("img[title*='Kalyan' i]").or_(
                    self._page.locator("[class*='logo'] img, a[class*='logo'] img").first
                )
            )
        )

    # ---- Auth / Login ----
    # Role-based (like getByRole('textbox', { name: 'Username' })) for forms with Username/Password labels
    @property
    def username_input(self) -> Locator:
        """Textbox with accessible name 'Username' (page.get_by_role('textbox', name='Username'))."""
        return self._page.get_by_role("textbox", name="Username")

    @property
    def password_input_by_role(self) -> Locator:
        """Textbox with accessible name 'Password' (page.get_by_role('textbox', name='Password'))."""
        return self._page.get_by_role("textbox", name="Password")

    @property
    def login_button(self) -> Locator:
        """Button with accessible name 'Login' (page.get_by_role('button', name='Login'))."""
        return self._page.get_by_role("button", name="Login").first

    @property
    def login_link(self) -> Locator:
        return self._page.get_by_role("link", name="Login")

    @property
    def email_input(self) -> Locator:
        return self._page.locator(
            "input[type='email'], input[name*='email' i], input[placeholder*='email' i], input[placeholder*='E-Mail' i]"
        ).first

    @property
    def password_input(self) -> Locator:
        return self._page.locator("input[type='password'], input[name*='password' i]").first

    @property
    def continue_button(self) -> Locator:
        return self._page.get_by_role("button", name="CONTINUE").or_(
            self._page.get_by_role("button", name="Continue")
        ).first

    @property
    def google_login_button(self) -> Locator:
        return self._page.get_by_role("button", name="LOGIN USING GOOGLE").or_(
            self._page.get_by_role("button", name="Login using Google").or_(
                self._page.locator("button:has-text('Google'), a:has-text('Google')").first
            )
        ).first

    # ---- Navigation (Kalyan) ----
    @property
    def link_shop_online(self) -> Locator:
        return self._page.get_by_role("link", name="Shop Online").first

    @property
    def link_jewellery(self) -> Locator:
        return self._page.get_by_role("link", name="Jewellery").first

    @property
    def link_rings(self) -> Locator:
        return self._page.get_by_role("link", name="Rings", exact=True).or_(
            self._page.locator("a").filter(has_text=re.compile(r"^Rings$"))
        ).first

    @property
    def link_earrings(self) -> Locator:
        return self._page.get_by_role("link", name="Earrings").or_(
            self._page.locator("a").filter(has_text=re.compile(r"^Earrings$"))
        ).first

    @property
    def link_store_locator(self) -> Locator:
        return self._page.get_by_role("link", name="STORE LOCATOR").or_(
            self._page.get_by_role("link", name="Store Locator")
        ).first

    # ---- Search ----
    @property
    def search_input(self) -> Locator:
        return self._page.locator(
            "input[type='search'], input[placeholder*='Search'], input[name*='search']"
        ).first

    @property
    def search_trigger(self) -> Locator:
        return self._page.locator("[class*='search'], button[aria-label*='search']").first

    @property
    def results_region(self) -> Locator:
        return self._page.locator(
            "[class*='search-result'], [class*='product-list'], main, .content"
        ).first

    # ---- Category / Listing ----
    @property
    def breadcrumb(self) -> Locator:
        return self._page.locator(
            "[class*='breadcrumb'], .breadcrumb, nav[aria-label*='breadcrumb']"
        ).first

    @property
    def filter_control(self) -> Locator:
        return self._page.locator("[class*='filter'], select, [role='listbox']").first

    @property
    def product_list_container(self) -> Locator:
        return self._page.locator("[class*='product'], [class*='item'], article").first

    @property
    def first_product_link(self) -> Locator:
        return self._page.locator(
            "[class*='product-card'] a, .product-item a, a[href*='/product/']:not([href*='review'])"
        ).first

    @property
    def first_product_link_listing(self) -> Locator:
        """First product link in the listing grid (Candere/Magento: product-items, product-item-link)."""
        return self._page.locator(
            ".product-items .product-item .product-item-link[href*='.html'], "
            ".product-items .product-item .product-item-photo a[href*='.html'], "
            "ol.products .product-item a.product-item-link[href*='.html'], "
            "ol.products .product-item .product-item-photo a[href*='.html'], "
            ".product-item-info a.product-item-link[href*='.html'], "
            "[class*='products-grid'] .product-item a[href*='.html'], "
            "[class*='product-item'] a[href*='.html']:not([href*='trending/']):not([href*='jewellery/']), "
            "main a[href*='.html']:not([href*='trending/']):not([href*='jewellery/']):not([href*='customer/'])"
        ).first

    # ---- Product detail / Cart ----
    @property
    def product_image(self) -> Locator:
        return self._page.locator("img").first

    @property
    def add_to_cart_button(self) -> Locator:
        """Add to Cart / Add to Bag button (Candere uses 'ADD TO CART' in UI)."""
        return self._page.get_by_role("button", name="Add to Cart").or_(
            self._page.get_by_role("button", name="ADD TO CART").or_(
                self._page.get_by_role("link", name="Add to Cart").or_(
                    self._page.get_by_role("link", name="ADD TO CART").or_(
                        self._page.locator(
                            "button:has-text('Add to Cart'), button:has-text('ADD TO CART'), "
                            "a:has-text('Add to Cart'), a:has-text('ADD TO CART')"
                        ).first
                    )
                )
            )
        ).first

    @property
    def cart_icon(self) -> Locator:
        return self._page.locator(
            "[class*='cart'], [aria-label*='cart'], [title*='Cart']"
        ).first

    @property
    def cart_line_items(self) -> Locator:
        """All cart line items (rows/cards) on cart/checkout bag page."""
        return self._page.locator(
            "[class*='cart-item'], [class*='cart__item'], [class*='line-item'], "
            "table.cart tbody tr, [class*='minicart'] [class*='item']"
        )

    def cart_item_remove_button(self, item_locator: Locator) -> Locator:
        """Remove button for a single cart line item (X or Remove link/button)."""
        return item_locator.locator(
            "[aria-label*='remove' i], [aria-label*='delete' i], [title*='Remove' i], [title*='Delete' i], "
            "button[class*='remove'], a[class*='remove'], .remove-item, [class*='remove-item']"
        ).first

    # ---- Store locator ----
    @property
    def store_search_input(self) -> Locator:
        return self._page.locator(
            "input[placeholder*='city'], input[placeholder*='search'], input[name*='search']"
        ).first

    def is_store_locator_url(self) -> bool:
        """True if current URL is store locator."""
        return "store" in self._page.url.lower() or "locator" in self._page.url.lower()

    def has_map_or_list_content(self) -> bool:
        """True if page content suggests map or store list."""
        content = self._page.content().lower()
        return "map" in content or "store" in content or "city" in content

    def search_store(self, city_or_query: str) -> None:
        """Fill store search and submit."""
        if self.store_search_input.count() > 0:
            self.store_search_input.fill(city_or_query)
            self.store_search_input.press("Enter")
            self._page.wait_for_timeout(1000)

    # ---- Overlay / Popup ----
    @property
    def cross_btn(self) -> Locator:
        return self._page.locator("#cross-btn").first

    @property
    def consent_frame(self):
        """Consent/cookie iframe (e.g. Candere Consent Management Popup)."""
        return self._page.frame_locator("iframe[title*='Consent'], iframe[id*='nitro']").first

    @property
    def nitro_popup_close(self) -> Locator:
        """Fallback close for nitro popup container."""
        return self._page.locator(
            "#nitroPopUpIframeContainer button, #nitroPopUpIframeContainer [class*='close']"
        ).first

    # ---- Dynamic locators (methods returning Locator for a given value) ----
    def get_text_locator(self, text: str, exact: bool = True) -> Locator:
        """Return locator for element containing exactly (or containing) given text."""
        if exact:
            return self._page.get_by_text(text, exact=True)
        return self._page.get_by_text(text)

    def get_role_button_locator(self, name: str) -> Locator:
        """Return locator for button with given accessible name."""
        return self._page.get_by_role("button", name=name)

    def get_role_link_locator(self, name: str) -> Locator:
        """Return locator for link with given accessible name."""
        return self._page.get_by_role("link", name=name)

    def get_option_locator(self, text: str) -> Locator:
        """Return locator for dropdown/select option (e.g. country, state, rank)."""
        return self._page.get_by_text(text, exact=True)
