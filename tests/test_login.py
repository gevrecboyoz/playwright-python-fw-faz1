import pytest
import allure
from playwright.sync_api import Page, expect

from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage
from utils.config import Config


@allure.suite("UI")
@allure.feature("Authentication")
@pytest.mark.login
@pytest.mark.smoke
class TestLogin:

    @allure.title("Standard user can log in successfully")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_successful_login(self, page: Page):
        login_page = LoginPage(page)
        login_page.navigate(Config.BASE_URL)
        login_page.login(Config.STANDARD_USER, Config.PASSWORD)
        expect(page).to_have_url(f"{Config.BASE_URL}/inventory.html")

    @allure.title("Inventory page title is 'Products' after login")
    @allure.severity(allure.severity_level.NORMAL)
    def test_inventory_title_after_login(self, page: Page):
        login_page = LoginPage(page)
        login_page.navigate(Config.BASE_URL)
        login_page.login(Config.STANDARD_USER, Config.PASSWORD)
        inventory_page = InventoryPage(page)
        assert inventory_page.get_page_title() == "Products"

    @allure.title("Locked-out user sees an error message")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_locked_user_cannot_login(self, page: Page):
        login_page = LoginPage(page)
        login_page.navigate(Config.BASE_URL)
        login_page.login(Config.LOCKED_USER, Config.PASSWORD)
        assert login_page.is_error_displayed(), "Error message should be visible"
        assert "locked out" in login_page.get_error_message().lower()

    @allure.title("Wrong password shows credential mismatch error")
    @allure.severity(allure.severity_level.NORMAL)
    def test_wrong_password_shows_error(self, page: Page):
        login_page = LoginPage(page)
        login_page.navigate(Config.BASE_URL)
        login_page.login(Config.STANDARD_USER, "wrong_password")
        assert login_page.is_error_displayed()
        assert "Username and password do not match" in login_page.get_error_message()

    @allure.title("Empty credentials show 'Username is required' error")
    @allure.severity(allure.severity_level.NORMAL)
    def test_empty_credentials_shows_error(self, page: Page):
        login_page = LoginPage(page)
        login_page.navigate(Config.BASE_URL)
        login_page.login("", "")
        assert login_page.is_error_displayed()
        assert "Username is required" in login_page.get_error_message()

    @allure.title("Invalid credential combinations are rejected")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize("username,password", [
        ("", "secret_sauce"),
        ("standard_user", ""),
        ("nonexistent", "secret_sauce"),
    ])
    def test_invalid_login_combinations(self, page: Page, username: str, password: str):
        login_page = LoginPage(page)
        login_page.navigate(Config.BASE_URL)
        login_page.login(username, password)
        assert login_page.is_error_displayed(), (
            f"Expected error for credentials: '{username}' / '{password}'"
        )

    @allure.title("Logout redirects back to the login page")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_logout_redirects_to_login(self, logged_in_page: Page):
        inventory_page = InventoryPage(logged_in_page)
        inventory_page.logout()
        expect(logged_in_page).to_have_url(Config.BASE_URL + "/")
