import json
import os
import allure
import pytest

from playwright.sync_api import Page, Browser, BrowserContext
from pages.login_page import LoginPage
from pages.inventory_page import InventoryPage
from utils.config import Config
from utils.logger import get_logger

logger = get_logger("conftest")

os.makedirs("reports/screenshots", exist_ok=True)
os.makedirs("allure-results", exist_ok=True)


@pytest.fixture(scope="session")
def browser_type_launch_args():
    return {
        "headless": Config.HEADLESS,
        "slow_mo": Config.SLOW_MO,
    }


@pytest.fixture(scope="session")
def browser_context_args():
    return {
        "viewport": {"width": 1440, "height": 900},
        "locale": "en-US",
    }


@pytest.fixture(scope="function")
def page(browser: Browser, browser_context_args: dict):
    context: BrowserContext = browser.new_context(**browser_context_args)
    page: Page = context.new_page()
    yield page
    context.close()


@pytest.fixture(scope="function")
def logged_in_page(page: Page):
    login_page = LoginPage(page)
    login_page.navigate(Config.BASE_URL)
    login_page.login(Config.STANDARD_USER, Config.PASSWORD)
    page.wait_for_url("**/inventory.html")
    logger.info("Pre-login fixture complete")
    yield page


@pytest.fixture(scope="function")
def inventory_page(logged_in_page: Page):
    return InventoryPage(logged_in_page)


@pytest.fixture(scope="session")
def users():
    with open("data/users.json") as f:
        return json.load(f)


def pytest_runtest_makereport(item, call):
    if call.when == "call" and call.excinfo is not None:
        page = item.funcargs.get("page") or item.funcargs.get("logged_in_page")
        if page:
            test_name = item.name.replace(" ", "_")
            screenshot_path = f"reports/screenshots/FAIL_{test_name}.png"
            try:
                page.screenshot(path=screenshot_path)
                logger.warning(f"Failure screenshot saved: {screenshot_path}")
                # attach screenshot to allure report
                with open(screenshot_path, "rb") as f:
                    allure.attach(
                        f.read(),
                        name=f"screenshot_{test_name}",
                        attachment_type=allure.attachment_type.PNG,
                    )
            except Exception as e:
                logger.error(f"Could not capture screenshot: {e}")
