"""
Test configuration: base URL and optional login credentials from environment.
Password must never be hardcoded; use KALYAN_TEST_PASSWORD env var or .env for login tests.
"""

import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BASE_URL = os.environ.get("KALYAN_BASE_URL", "https://www.kalyanjewellers.net/")
CANDERE_URL = os.environ.get("KALYAN_CANDERE_URL", "https://www.candere.com/")
TEST_USER_EMAIL = os.environ.get("KALYAN_TEST_EMAIL", "vgvidyageorge@gmail.com")
TEST_USER_PASSWORD = os.environ.get("KALYAN_TEST_PASSWORD", "")
