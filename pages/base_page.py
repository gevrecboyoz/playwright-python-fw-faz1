from playwright.sync_api import Page, expect
from utils.logger import get_logger

logger = get_logger(__name__)


class BasePage:
    def __init__(self, page: Page):
        self.page = page

    def navigate(self, url: str):
        logger.info(f"Navigating to: {url}")
        self.page.goto(url)

    def get_title(self) -> str:
        return self.page.title()

    def wait_for_url(self, url_pattern: str, timeout: int = 10_000):
        self.page.wait_for_url(url_pattern, timeout=timeout)

    def take_screenshot(self, name: str = "screenshot"):
        path = f"reports/screenshots/{name}.png"
        self.page.screenshot(path=path)
        logger.debug(f"Screenshot saved: {path}")

    def get_text(self, locator: str) -> str:
        return self.page.locator(locator).inner_text()

    def is_visible(self, locator: str) -> bool:
        return self.page.locator(locator).is_visible()

    def click(self, locator: str):
        logger.debug(f"Clicking: {locator}")
        self.page.locator(locator).click()

    def fill(self, locator: str, value: str):
        logger.debug(f"Filling '{locator}' with value")
        self.page.locator(locator).fill(value)
