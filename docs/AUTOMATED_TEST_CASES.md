# Final List of Automated Test Cases (Kalyan)

All Playwright + Pytest UI tests in the Kalyan project. Run with `pytest -v` from project root.

---

## Summary by Area

| Area | File | Count |
|------|------|-------|
| Auth (Candere loads) | test_auth.py | 2 |
| Homepage (Kalyan + cross-domain) | test_homepage.py | 8 |
| Navigation (Candere categories/nav) | test_navigation.py | 7 |
| Product / store / cart | test_product_ui.py | 4 |
| **Total** | | **21** |

---

## test_auth.py (2) — Auth / Candere availability

| # | Test | Markers |
|---|------|---------|
| 1 | `test_candere_url_loads` | regression, auth |
| 2 | `test_candere_page_has_body_content` | regression, auth |

---

## test_homepage.py (8) — Kalyan home and cross-domain

| # | Test | Markers |
|---|------|---------|
| 3 | `test_homepage_ui_load_and_layout` | regression, smoke, homepage |
| 4 | `test_navigation_menu_categories` | regression, smoke, homepage |
| 5 | `test_shop_online_link_redirects_to_candere` | vidya, homepage |
| 6 | `test_jewellery_earrings_navigation` | regression, smoke, homepage |
| 7 | `test_kalyan_base_url_loads` | regression, homepage |
| 8 | `test_store_locator_link_visible_on_kalyan` | regression, homepage |
| 9 | `test_kalyan_footer_has_links` | regression, homepage |
| 10 | `test_kalyan_main_nav_visible` | regression, homepage |

---

## test_navigation.py (7) — Candere navigation and categories

| # | Test | Markers |
|---|------|---------|
| 11 | `test_candere_earrings_category_loads` | regression, navigation |
| 12 | `test_product_category_filtering` | regression, navigation |
| 13 | `test_candere_bestsellers_category_loads` | regression, navigation |
| 14 | `test_candere_home_loads_header_visible` | regression, navigation |
| 15 | `test_candere_category_direct_url` | regression, navigation |
| 16 | `test_candere_nav_or_footer_visible` | regression, navigation |
| 17 | `test_candere_new_arrivals_loads` | regression, navigation |

---

## test_product_ui.py (4) — Product, cart, store locator

| # | Test | Markers |
|---|------|---------|
| 18 | `test_candere_necklace_category_loads` | regression, product |
| 19 | `test_store_locator_page` | regression, product |
| 20 | `test_candere_cart_or_wishlist_visible_after_landing` | regression, product |
| 21 | `test_shop_online_first_item_add_to_cart_verify_remove` | regression, product, smoke |

---

## Run by marker

| Marker | Command | Count |
|--------|---------|-------|
| smoke | `pytest -m smoke -v` | 5 |
| homepage | `pytest -m homepage -v` | 8 |
| navigation | `pytest -m navigation -v` | 7 |
| auth | `pytest -m auth -v` | 2 |
| product | `pytest -m product -v` | 4 |
| regression | `pytest -m regression -v` | 21 |

**MCP server (Cursor):** Use the `run-shop-online-cart-test` server to run only the Shop Online -> first item -> add to cart -> verify -> remove test.
