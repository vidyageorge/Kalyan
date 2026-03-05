# Kalyan Jewellers / Candere – Pytest + Playwright

UI automation for [Kalyan Jewellers](https://www.kalyanjewellers.net/) and [Candere](https://www.candere.com/) using pytest and Playwright (Python). Structure aligned with a standard Playwright POM layout.

## Folder structure (matches Playwright POM layout)

```
Kalyan/
  fixtures/             # Shared fixtures
  pages/                # Page Object Model (base_page, home_page, category_page, ...)
  playwright-report/    # Playwright HTML report output
  test-results/         # Test artifacts (screenshots, traces)
  tests/                # Test scripts
    test_files/         # Test assets
      sample_photo.png
      testing.pdf
    test_homepage.py
    test_auth.py
    test_navigation.py
    test_product_ui.py
    conftest.py         # Pytest/Playwright fixtures
    ...
  utils/                # Utilities (overlay_handler)
  config.py             # BASE_URL, CANDERE_URL (like playwright.config.ts)
  README.md
  requirements.txt      # Dependencies (like package.json)
  auth.json             # Saved session state (like storageState.json)
  pytest.ini
```

## Run tests

```bash
pip install -r requirements.txt
playwright install
pytest tests/ -v
```

**Demo (20 tests):** The suite has 20 test cases. Run full suite: `pytest tests/ -v`. Run smoke only: `pytest tests/ -v -m smoke`.

**Parallel run (pytest-xdist):** Run tests in parallel with multiple workers: `pytest tests/ -v -n auto` (auto-detect CPU count) or `pytest tests/ -v -n 4` (4 workers). Each worker gets its own browser context; use `-n auto` for faster runs.

Optional: log in once and save session so tests run authenticated (no OTP in runs):

```bash
python scripts/save_google_login_state.py
# Log in in the browser, then press Enter to save auth.json
pytest tests/ -v
```

## Allure report (view and host)

Tests write raw results to `allure-results/`. To view or host the report you need the **Allure Commandline** (not a Python package).

**1. Install Allure CLI (one of):**

- **Windows (scoop):** `scoop install allure`
- **npm:** `npm install -g allure-commandline`
- **Manual:** Download from [allure-framework/allure2](https://github.com/allure-framework/allure2/releases), unzip, add `bin` to PATH.

**2. Generate the report (after running tests):**

```bash
# Optional: clean previous results so the report shows only this run (see note below)
# Windows: rmdir /s /q allure-results 2>nul & mkdir allure-results
# macOS/Linux: rm -rf allure-results && mkdir allure-results

pytest tests/ -v
allure generate allure-results -o allure-report --clean
```

If you see more "test cases" in Allure than pytest collected (e.g. 29 vs 20), it is usually because (1) **pytest-rerunfailures** is installed and failed tests were retried (each attempt is a separate result), or (2) **allure-results** contained results from a previous run. Clean `allure-results` before the run and/or run without retries to get a 1:1 count.

**3. View locally:**

- **Open in browser (one-shot):**  
  `allure serve allure-results`  
  (generates a temporary report and opens it in the default browser.)

- **Open existing report folder:**  
  `allure open allure-report`  
  (opens the already-generated `allure-report` folder in the browser.)

**4. Host the report (share with team / client):**

- **Option A – Python (no Allure CLI needed to view):**  
  After `allure generate ...`, serve the folder as static files:
  ```bash
  cd allure-report
  python -m http.server 8080
  ```
  Then open `http://localhost:8080` in the browser. You can also copy `allure-report` to any web server (IIS, nginx, S3, etc.) and open `index.html` (or the root URL).

- **Option B – Allure’s built-in server:**  
  `allure open allure-report --port 8080`  
  Opens the report in the browser; it runs a small server on port 8080.

- **Option C – CI (e.g. Jenkins, Azure Pipelines, GitHub Actions):**  
  Publish the `allure-report` directory (or `allure-results` and run `allure generate` in CI) as the report artifact so the pipeline UI can link to the Allure report.

Add `allure-report/` to `.gitignore` if you generate it locally and do not want to commit it.
