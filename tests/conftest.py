"""
Playwright driver setup and teardown for Kalyan Jewellers UI tests.
Provides base URL, context defaults, Page Object Model fixtures, and Allure reporting.
When auth.json exists (from one-time login script), contexts start with that session (Option 2: bypass login).
Uses advanced overlay handling: block Nitro/popup routes so overlays never load (most stable for live sites).
"""

import os
import shutil
from typing import Optional

import pytest
from playwright.sync_api import Page

from pages import CategoryPage, HomePage, ProductDetailPage
from utils.overlay_handler import register_block_popup_routes


BASE_URL = "https://www.kalyanjewellers.net/"
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
# Option 2: reuse session (login once manually, save state, no OTP in tests). First existing file wins.
_AUTH_CANDIDATES = [
    os.path.join(_PROJECT_ROOT, "auth.json"),
    os.path.join(_PROJECT_ROOT, "auth_state.json"),
]


def _resolve_auth_state_path() -> Optional[str]:
    explicit = os.environ.get("KALYAN_AUTH_STATE", "").strip()
    if explicit:
        return explicit
    for path in _AUTH_CANDIDATES:
        if os.path.isfile(path):
            return path
    return os.path.join(_PROJECT_ROOT, "auth.json")


AUTH_STATE_PATH = _resolve_auth_state_path()

ALLURE_RESULTS_DIR = os.path.join(_PROJECT_ROOT, "allure-results")


def pytest_configure(config: pytest.Config) -> None:
    """Clear allure-results at session start (main process only) so report shows only this run (20 cases)."""
    if getattr(config, "workerinput", None) is None:
        if os.path.isdir(ALLURE_RESULTS_DIR):
            try:
                shutil.rmtree(ALLURE_RESULTS_DIR)
                os.makedirs(ALLURE_RESULTS_DIR, exist_ok=True)
            except OSError:
                pass


@pytest.fixture
def block_popup_routes(context):  # noqa: ARG001
    """Register route blocking so Nitro/marketing popups never load (runs before page is created)."""
    register_block_popup_routes(context)
    yield


@pytest.fixture
def page(block_popup_routes, context):  # noqa: ARG001
    """Create page from context after popup routes are blocked (overrides plugin default)."""
    page_obj = context.new_page()
    page_obj.set_default_navigation_timeout(60000)
    page_obj.set_default_timeout(30000)
    return page_obj


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict) -> dict:
    """Override context with viewport, base URL, and optional saved login state (Google sign-in)."""
    args = {
        **browser_context_args,
        "viewport": {"width": 1280, "height": 720},
        "ignore_https_errors": True,
        "permissions": ["geolocation"],
    }
    if os.path.isfile(AUTH_STATE_PATH):
        args["storage_state"] = AUTH_STATE_PATH
    return args


@pytest.fixture(scope="session")
def base_url() -> str:
    """Base URL for the application under test (session-scoped for pytest-base-url)."""
    return BASE_URL


@pytest.fixture
def home_page_obj(page: Page, base_url: str) -> HomePage:
    """Home page object; does not navigate. Use home_page_obj.goto() or navigate in test."""
    return HomePage(page, base_url)


@pytest.fixture
def category_page_obj(page: Page, base_url: str) -> CategoryPage:
    """Category/listing page object for current page."""
    return CategoryPage(page, base_url)


@pytest.fixture
def product_detail_page_obj(page: Page, base_url: str) -> ProductDetailPage:
    """Product detail page object for current page."""
    return ProductDetailPage(page, base_url)


def _get_page_from_node(node: pytest.Item) -> Optional[Page]:
    """Resolve Playwright page from test node (direct fixture or via page object)."""
    if not hasattr(node, "funcargs"):
        return None
    page = node.funcargs.get("page", None)
    if page is not None:
        return page
    for key in ("home_page_obj", "category_page_obj", "product_detail_page_obj"):
        obj = node.funcargs.get(key, None)
        if obj is not None and hasattr(obj, "page"):
            return obj.page
    return None


def pytest_exception_interact(node: pytest.Item, call: pytest.CallInfo, report: pytest.TestReport) -> None:
    """On test failure, attach screenshot and page URL to Allure report."""
    try:
        import allure
        page = _get_page_from_node(node)
        if page is not None and report.failed:
            screenshot_bytes = page.screenshot()
            if screenshot_bytes:
                allure.attach(
                    screenshot_bytes,
                    name="failure_screenshot",
                    attachment_type=allure.attachment_type.PNG,
                )
            allure.attach(
                page.url,
                name="page_url",
                attachment_type=allure.attachment_type.URI_LIST,
            )
    except Exception:
        pass
