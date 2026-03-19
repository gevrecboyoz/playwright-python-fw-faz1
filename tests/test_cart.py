import pytest
import allure
from playwright.sync_api import Page, expect

from pages.inventory_page import InventoryPage
from pages.cart_page import CartPage
from utils.config import Config


@allure.suite("UI")
@allure.feature("Cart & Checkout")
@pytest.mark.cart
@pytest.mark.regression
class TestCart:
    ITEM_1 = "Sauce Labs Backpack"
    ITEM_2 = "Sauce Labs Fleece Jacket"

    def _add_items_and_go_to_cart(
        self, inventory_page: InventoryPage, logged_in_page: Page, *items
    ) -> CartPage:
        for item in items:
            inventory_page.add_item_to_cart(item)
        inventory_page.go_to_cart()
        return CartPage(logged_in_page)

    @allure.title("Added item appears in cart")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_added_item_appears_in_cart(self, inventory_page: InventoryPage, logged_in_page: Page):
        cart = self._add_items_and_go_to_cart(inventory_page, logged_in_page, self.ITEM_1)
        assert self.ITEM_1 in cart.get_cart_item_names()

    @allure.title("Cart shows correct item count for multiple products")
    @allure.severity(allure.severity_level.NORMAL)
    def test_cart_shows_correct_item_count(self, inventory_page: InventoryPage, logged_in_page: Page):
        cart = self._add_items_and_go_to_cart(
            inventory_page, logged_in_page, self.ITEM_1, self.ITEM_2
        )
        assert cart.get_cart_item_count() == 2

    @allure.title("Removing an item from cart leaves other items intact")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_remove_item_from_cart(self, inventory_page: InventoryPage, logged_in_page: Page):
        cart = self._add_items_and_go_to_cart(
            inventory_page, logged_in_page, self.ITEM_1, self.ITEM_2
        )
        cart.remove_item(self.ITEM_1)
        remaining = cart.get_cart_item_names()
        assert self.ITEM_1 not in remaining
        assert self.ITEM_2 in remaining

    @allure.title("Continue Shopping returns to inventory")
    @allure.severity(allure.severity_level.NORMAL)
    def test_continue_shopping_returns_to_inventory(
        self, inventory_page: InventoryPage, logged_in_page: Page
    ):
        cart = self._add_items_and_go_to_cart(inventory_page, logged_in_page, self.ITEM_1)
        cart.continue_shopping()
        expect(logged_in_page).to_have_url(f"{Config.BASE_URL}/inventory.html")

    @allure.title("Full checkout flow completes with confirmation message")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_full_checkout_flow(self, inventory_page: InventoryPage, logged_in_page: Page):
        cart = self._add_items_and_go_to_cart(inventory_page, logged_in_page, self.ITEM_1)
        cart.proceed_to_checkout()
        expect(logged_in_page).to_have_url(f"{Config.BASE_URL}/checkout-step-one.html")

        cart.fill_checkout_info("John", "Doe", "12345")
        expect(logged_in_page).to_have_url(f"{Config.BASE_URL}/checkout-step-two.html")

        total = cart.get_total_price()
        assert "$" in total, f"Unexpected total format: {total}"

        cart.finish_order()
        confirmation = cart.get_confirmation_message()
        assert "Thank you" in confirmation, f"Unexpected confirmation: {confirmation}"

    @allure.title("Checkout requires first name — empty field blocks progress")
    @allure.severity(allure.severity_level.NORMAL)
    def test_checkout_requires_first_name(self, inventory_page: InventoryPage, logged_in_page: Page):
        cart = self._add_items_and_go_to_cart(inventory_page, logged_in_page, self.ITEM_1)
        cart.proceed_to_checkout()
        cart.fill_checkout_info("", "Doe", "12345")
        expect(logged_in_page).to_have_url(f"{Config.BASE_URL}/checkout-step-one.html")
