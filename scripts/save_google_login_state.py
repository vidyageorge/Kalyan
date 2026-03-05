"""
One-time script: open Candere, click Login, then either use Google or email+OTP.
After you are fully logged in, press Enter to save browser state. Tests then run logged in.

Run from project root:
  python scripts/save_google_login_state.py

Two options:
  - LOGIN USING GOOGLE: complete Google sign-in in the browser (no OTP).
  - Email + CONTINUE: Candere sends a 6-digit OTP to your email. Enter the OTP in the
    "OTP Verification" modal, click LOGIN, then press Enter here to save state.

When you see Candere with yourself logged in (no login modal), press Enter in this terminal.
State is saved to auth.json. Do not commit that file. Tests reuse it via storage_state (Option 2).
"""

import os
import sys

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from playwright.sync_api import sync_playwright

CANDERE_URL = "https://www.candere.com/"
STATE_PATH = os.environ.get("KALYAN_AUTH_STATE", "auth.json")


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1280, "height": 720},
            ignore_https_errors=True,
            permissions=["geolocation"],
        )
        # Do not block nitro/popup routes here: Candere login/OTP may use those paths; blocking causes spinner to hang.
        page = context.new_page()
        page.goto(CANDERE_URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(3000)
        from pages.base_page import dismiss_popups_on_page, dismiss_consent_popup
        dismiss_popups_on_page(page, timeout_ms=5000, passes=4)
        dismiss_consent_popup(page, timeout_ms=5000)
        page.wait_for_timeout(2000)

        login_trigger = page.get_by_role("link", name="Login").or_(
            page.get_by_role("button", name="Login").or_(
                page.locator("a:has-text('Login'), button:has-text('Login')").first
            )
        ).first
        try:
            login_trigger.wait_for(state="visible", timeout=30000)
            login_trigger.click(timeout=10000)
            page.wait_for_timeout(2000)
        except Exception:
            print("Login link not clicked by script. Click Login in the browser yourself.")

        print("")
        print("Do the rest manually in the browser:")
        print("  - LOGIN USING GOOGLE, or")
        print("  - Enter email, CONTINUE, then enter OTP from email and click LOGIN.")
        print("When you see Candere with yourself logged in (no login modal), come back here and press Enter to save state.")
        print("")
        input()
        context.storage_state(path=STATE_PATH)
        browser.close()
        print(f"Saved to {STATE_PATH}. Run pytest; tests will start logged in.")


if __name__ == "__main__":
    main()
