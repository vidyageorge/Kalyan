"""
Overlay handler for live e-commerce: close Scratch & Win / Signup popups safely.
Candere uses #cross-btn (onclick=floatToLeft) to close the overlay.
Optional: block Nitro/marketing iframes so popup never loads.
"""

from typing import TYPE_CHECKING

from playwright.sync_api import Page

if TYPE_CHECKING:
    from playwright.sync_api import BrowserContext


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
