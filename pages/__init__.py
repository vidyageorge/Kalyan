"""
Page Object Model for Kalyan Jewellers UI tests.
Common locators in pages.locators.CommonLocators (static + dynamic get_*_locator methods).
"""

from pages.base_page import BasePage
from pages.category_page import CategoryPage
from pages.home_page import HomePage
from pages.locators import CommonLocators
from pages.product_detail_page import ProductDetailPage

__all__ = [
    "BasePage",
    "CategoryPage",
    "CommonLocators",
    "HomePage",
    "ProductDetailPage",
]
