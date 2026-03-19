import pytest
import allure
from playwright.sync_api import Page, expect

from pages.inventory_page import InventoryPage
from utils.config import Config


@allure.suite("UI")
@allure.feature("Inventory")
@pytest.mark.regression
class TestInventory:

    @allure.title("Product list contains exactly 6 items")
    @allure.severity(allure.severity_level.NORMAL)
    def test_products_are_listed(self, inventory_page: InventoryPage):
        items = inventory_page.get_all_item_names()
        assert len(items) == 6, f"Expected 6 products, got {len(items)}"

    @allure.title("All product prices are positive numbers")
    @allure.severity(allure.severity_level.NORMAL)
    def test_all_prices_are_positive(self, inventory_page: InventoryPage):
        prices = inventory_page.get_all_prices()
        for price in prices:
            assert price > 0, f"Found non-positive price: {price}"

    @allure.title("Adding one item updates cart badge to 1")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_add_single_item_updates_cart_badge(self, inventory_page: InventoryPage):
        assert inventory_page.get_cart_count() == 0
        inventory_page.add_item_to_cart("Sauce Labs Backpack")
        assert inventory_page.get_cart_count() == 1

    @allure.title("Adding three items shows count 3 on cart badge")
    @allure.severity(allure.severity_level.NORMAL)
    def test_add_multiple_items_updates_cart_count(self, inventory_page: InventoryPage):
        inventory_page.add_item_to_cart("Sauce Labs Backpack")
        inventory_page.add_item_to_cart("Sauce Labs Bike Light")
        inventory_page.add_item_to_cart("Sauce Labs Bolt T-Shirt")
        assert inventory_page.get_cart_count() == 3

    @allure.title("Products are sorted alphabetically A → Z")
    @allure.severity(allure.severity_level.MINOR)
    def test_sort_by_name_ascending(self, inventory_page: InventoryPage):
        inventory_page.sort_by("az")
        items = inventory_page.get_all_item_names()
        assert items == sorted(items), "Items are not sorted A-Z"

    @allure.title("Products are sorted alphabetically Z → A")
    @allure.severity(allure.severity_level.MINOR)
    def test_sort_by_name_descending(self, inventory_page: InventoryPage):
        inventory_page.sort_by("za")
        items = inventory_page.get_all_item_names()
        assert items == sorted(items, reverse=True), "Items are not sorted Z-A"

    @allure.title("Products are sorted by price low → high")
    @allure.severity(allure.severity_level.MINOR)
    def test_sort_by_price_low_to_high(self, inventory_page: InventoryPage):
        inventory_page.sort_by("lohi")
        prices = inventory_page.get_all_prices()
        assert prices == sorted(prices), "Prices are not sorted low to high"

    @allure.title("Products are sorted by price high → low")
    @allure.severity(allure.severity_level.MINOR)
    def test_sort_by_price_high_to_low(self, inventory_page: InventoryPage):
        inventory_page.sort_by("hilo")
        prices = inventory_page.get_all_prices()
        assert prices == sorted(prices, reverse=True), "Prices are not sorted high to low"

    @allure.title("Cart icon navigates to cart page")
    @allure.severity(allure.severity_level.NORMAL)
    def test_cart_icon_navigates_to_cart(self, inventory_page: InventoryPage, logged_in_page: Page):
        inventory_page.go_to_cart()
        expect(logged_in_page).to_have_url(f"{Config.BASE_URL}/cart.html")
