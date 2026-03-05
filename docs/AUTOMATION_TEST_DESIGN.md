# How to Design Automation Test Cases (Kalyan + Candere)

A practical guide to designing, naming, and organizing automation cases for the two-site setup.

---

## 1. Design principles

| Principle | How to apply |
|-----------|-----------------------------|
| **One flow per test** | Each test does one user journey (e.g. "open home, click Jewellery -> Rings, assert category"). No branching into multiple flows. |
| **Domain-aware** | Know which site you are on: Kalyan (brand, store locator, Shop Online) vs Candere (cart, login, checkout). Assert and interact accordingly. |
| **Stable over complete** | Prefer fewer, stable tests (with overlay handling, skips when element missing) over many flaky ones. |
| **Risk-based** | Prioritize: critical paths (login, cart, payment entry), then navigation and discovery, then cosmetic. |
| **Reusable building blocks** | Use page objects and locators from one place; tests only orchestrate (goto, click, assert). |

---

## 2. Split by site and layer

Design cases in two layers, then combine where flows cross.

### Kalyan (brand layer) – base_url

- **Layout and trust:** Home loads, header/footer/nav/logo visible.
- **Discovery:** Main nav (Jewellery -> Rings / Earrings); accept redirect to Candere if that is product behaviour.
- **Store locator:** Open store locator, assert map/list, search by city.
- **Shop Online:** Click opens Candere (new tab); assert Candere URL.

**Do not expect on Kalyan:** Cart, checkout, login (those live on Candere).

### Candere (commerce layer) – CANDERE_URL

- **Auth:** Login modal opens; wrong credentials show error; with env password, real login succeeds.
- **Discovery:** Category listing, filters, product list.
- **PDP:** First product opens; image, title, Add to Cart visible.
- **Cart:** Add to cart; cart icon/quantity (if available).
- **Account (when logged in):** My Orders, profile (optional; can be separate suite).

**Do not expect on Candere:** Kalyan-only elements (e.g. Kalyan store locator on Kalyan domain).

### Cross-domain flows

- Start on Kalyan -> Shop Online -> land on Candere -> browse/cart/login.
- Start on Kalyan -> Jewellery -> Rings -> land on Candere category page.
- Design one test per cross-domain path; assert final state on the correct domain.

---

## 3. Test levels and markers

Use levels to decide what to run when (CI smoke vs full regression).

| Level | Purpose | Markers | Examples |
|-------|---------|---------|----------|
| **Smoke** | Fast check that main entry points work | `@pytest.mark.smoke` | Home loads, main nav (Jewellery -> Rings), Shop Online -> Candere |
| **Regression** | Full suite before release | `@pytest.mark.regression` | All stable cases including auth, search, PDP, cart, store locator |
| **Feature tags** | Run by area | `homepage`, `auth`, `navigation`, `product` | Run only auth or only product tests |

Design so that:

- Every test has exactly one "level" (smoke or not) and at least one feature tag.
- Smoke tests are short, minimal, and domain-aware (Kalyan vs Candere).

---

## 4. How to derive cases from user journeys

Turn a user story into a test by: **Given / When / Then** (or Arrange / Act / Assert).

**Example 1 – Kalyan store locator**

- **User story:** As a user, I open the Kalyan site and find a store by city.
- **Given:** User is on Kalyan (home or any page where store locator is available).
- **When:** User opens Store Locator and searches for a city (e.g. Mumbai).
- **Then:** Page shows store locator UI (URL or content indicates map/list) and search is performed without error.
- **Test name:** `test_store_locator_page` (or `test_store_locator_search_by_city`).
- **Implementation:** `home_page_obj.goto()` -> `click_store_locator()` -> assert locator URL/content -> `locators.search_store("Mumbai")`.

**Example 2 – Candere login modal**

- **User story:** As a user, I can open the login modal on Candere and see email/Google option.
- **Given:** User is on Candere, not logged in.
- **When:** User clicks Login (after overlays dismissed).
- **Then:** Modal shows email field or "LOGIN USING GOOGLE" (or test skips if already logged in).
- **Test name:** `test_login_signup_ui_opens`.
- **Implementation:** goto Candere, dismiss overlays/consent, wait for Login link, click, assert modal content; skip if "Log Out"/"My Orders" visible.

**Example 3 – Cross-domain: Shop Online**

- **User story:** From Kalyan, user can go to online shopping (Candere).
- **Given:** User is on Kalyan home.
- **When:** User clicks "Shop Online".
- **Then:** A new tab opens and shows Candere (URL contains candere).
- **Test name:** `test_shop_online_link_redirects_to_candere`.
- **Implementation:** goto Kalyan, click_shop_online(), assert returned page URL contains "candere".

Use the same pattern for any new journey: write Given/When/Then, then one test per scenario, using existing page objects and locators.

---

## 5. Naming and structure

**Test name:** `test_<action_or_outcome>_<optional_context>`.

- Good: `test_homepage_ui_load_and_layout`, `test_shop_online_link_redirects_to_candere`, `test_login_signup_ui_opens`, `test_store_locator_page`.
- Avoid: `test_1`, `test_kalyan` (too vague).

**File layout (current and recommended):**

- `test_homepage.py` – Kalyan home, layout, main nav, Shop Online.
- `test_auth.py` – Candere login/signup and credentials.
- `test_navigation.py` – Search, category, product listing, PDP (including cross-domain).
- `test_product_ui.py` – Add to cart, store locator (and other product-related UI).

**Docstring per test:** One line on intent; optional second line on skip/domain (e.g. "Skips if already logged in", "Accepts Kalyan or Candere category URL").

---

## 6. Suggested case checklist (current + optional)

Use this as a design checklist; add only what you need and can maintain.

**Kalyan (homepage / brand)**

- [x] Home loads; header, footer, nav, logo visible.
- [x] Jewellery -> Rings (accept Kalyan or Candere category URL).
- [x] Shop Online opens Candere in new tab.
- [x] Store locator opens; map/list and city search work.

**Candere (auth)**

- [x] Login modal opens (email or Google); skip if already logged in.
- [x] Wrong credentials show error (or skip if no trigger).
- [x] Real login with env password (optional; when KALYAN_TEST_PASSWORD set).

**Candere (navigation / discovery)**

- [x] Header search shows results (or skip if overlay/structure blocks).
- [x] Category filtering (e.g. Jewellery -> Earrings).
- [x] First product opens PDP (image, Add to Cart); skip if no product link.

**Candere (product / cart)**

- [x] Add to cart from PDP; cart icon present (or skip if no product).
- [x] Shop Online -> first item -> add to cart -> verify item in list -> remove items (full cart flow; run via MCP).
- [ ] Checkout steps (optional; high maintenance, consider manual or separate suite).

**Cross-domain**

- [x] Kalyan -> Shop Online -> Candere.
- [x] Kalyan -> Jewellery -> Rings -> Candere category (handled in navigation test).

Design new cases by adding one row to this list: user journey, domain(s), Given/When/Then, then implement with existing POM and markers.

---

## 7. Handling flakiness and environment

When designing a new case, decide upfront:

| Concern | Design choice |
|---------|----------------|
| **Overlays** | Rely on route blocking + dismiss after goto; do not depend on overlays being absent. |
| **Login link missing** | Skip or pass when "My Account"/"Log Out" visible (already logged in). |
| **OTP** | Do not automate OTP; use auth.json for logged-in runs. |
| **Domain** | Assert URL contains kalyanjewellers or candere where it matters; use the right page object for the current domain. |
| **Missing element** | Use `pytest.skip("reason")` with a clear message (e.g. "No product link on Candere landing") instead of failing. |
| **New tab** | Use `context.expect_page()` and the returned page for Candere flows. |

---

## 8. Using pause and Playwright Inspector to record

To record actions and generate Playwright code:

1. **Add `page.pause()`** in your test where you want the Inspector to open (e.g. after navigating to the page you want to interact with). Use the Playwright `page` object (e.g. inject the `page` fixture, or use `home_page_obj.page` / `candere_page`).

2. **Run the test in headed mode** so the browser window is visible:
   ```bash
   pytest tests/test_product_ui.py::test_playwright_record_pause -v --headed
   ```
   Or set debug so the Inspector opens as soon as the test runs:
   ```bash
   PWDEBUG=1 pytest tests/test_product_ui.py::test_playwright_record_pause -v --headed
   ```

3. **When execution hits `page.pause()`**, the Playwright Inspector opens. In the Inspector:
   - Use **Record** to start recording: perform clicks, fills, etc. in the browser; the Inspector generates locator code.
   - Use **Step over** to run the next test line and inspect state.
   - Copy the generated code into your test or page object.

4. **Remove or comment out `page.pause()`** before committing so the suite does not block in CI.

---

## 9. Summary

- **Design:** One test per user journey; domain-aware (Kalyan vs Candere); risk-based and stable.
- **Structure:** Organize by feature (homepage, auth, navigation, product); use markers (smoke, regression, feature tags).
- **Derive cases:** Given/When/Then from user stories; name and docstring clear; reuse POM and locators.
- **Stabilize:** Overlay handling, auth.json, skips when element missing or already logged in, cross-domain handling via URL asserts and correct page object.

Use this document when adding or reviewing automation cases so the suite stays consistent and maintainable. Use **pause + Inspector Record** (Section 8) when you need to capture new selectors or flows.
