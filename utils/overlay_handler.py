"""
Overlay handler for live e-commerce: close Scratch & Win / Signup popups safely.
Candere uses #cross-btn (onclick=floatToLeft) to close the overlay.
Optional: block Nitro/marketing iframes so popup never loads.
Blocks automatic redirect from Kalyan to Candere until allow_candere_navigation() is called.
"""

from typing import TYPE_CHECKING

from playwright.sync_api import Page, Route

if TYPE_CHECKING:
    from playwright.sync_api import BrowserContext


ALLOW_CANDERE_ATTR = "_allow_candere_navigation"


def register_block_candere_redirect(context: "BrowserContext", kalyan_base_url: str) -> None:
    """
    Intercept navigations to Candere; redirect back to Kalyan unless navigation was allowed.
    Call allow_candere_navigation(context) before clicking Shop Online so that click can open Candere.
    """
    context.__dict__[ALLOW_CANDERE_ATTR] = False

    def _handler(route: Route) -> None:
        if context.__dict__.get(ALLOW_CANDERE_ATTR, False):
            route.continue_()
            return
        route.fulfill(status=302, headers={"Location": kalyan_base_url.rstrip("/") + "/"})

    try:
        context.route("**candere.com**", _handler)
    except Exception:
        pass


def allow_candere_navigation(context: "BrowserContext") -> None:
    """Allow the next navigation to Candere (e.g. after clicking Shop Online)."""
    context.__dict__[ALLOW_CANDERE_ATTR] = True


def close_overlay_if_present(page: Page, timeout_ms: int = 3000) -> bool:
    """
    Close Candere overlay (Scratch & Win / SIGN UP PLAY & WIN) if present.
    Clicks #cross-btn. Returns True if overlay was closed, False otherwise.
    """
    try:
        loc = page.locator("#cross-btn")
        if loc.count() > 0 and loc.is_visible(timeout=timeout_ms):
            loc.click(timeout=timeout_ms)
            page.wait_for_timeout(500)
            return True
    except Exception:
        pass
    return False


def register_block_popup_routes(context: "BrowserContext") -> None:
    """
    Block Nitro / marketing popup requests so overlay never loads.
    Call once per context (e.g. in a pytest fixture) before navigating.
    """
    try:
        context.route("**/nitro/**", lambda route: route.abort())
        context.route("**/popup**", lambda route: route.abort())
    except Exception:
        pass
