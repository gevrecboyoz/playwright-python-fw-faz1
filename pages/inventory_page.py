from playwright.sync_api import Page
from pages.base_page import BasePage
from utils.logger import get_logger

logger = get_logger(__name__)


class InventoryPage(BasePage):
    TITLE = ".title"
    INVENTORY_ITEMS = ".inventory_item"
    ITEM_NAME = ".inventory_item_name"
    ITEM_PRICE = ".inventory_item_price"
    SORT_DROPDOWN = "[data-test='product_sort_container']"
    CART_ICON = ".shopping_cart_link"
    CART_BADGE = ".shopping_cart_badge"
    BURGER_MENU = "#react-burger-menu-btn"
    LOGOUT_LINK = "#logout_sidebar_link"

    def __init__(self, page: Page):
        super().__init__(page)

    def get_page_title(self) -> str:
        return self.get_text(self.TITLE)

    def get_all_item_names(self) -> list[str]:
        return self.page.locator(self.ITEM_NAME).all_inner_texts()

    def get_all_prices(self) -> list[float]:
        raw = self.page.locator(self.ITEM_PRICE).all_inner_texts()
        return [float(p.replace("$", "")) for p in raw]

    def add_item_to_cart(self, item_name: str):
        # find the item container and click its add to cart button
        item_locator = self.page.locator(self.INVENTORY_ITEMS).filter(
            has_text=item_name
        )
        item_locator.locator("button").click()
        logger.info(f"Added to cart: {item_name}")

    def get_cart_count(self) -> int:
        badge = self.page.locator(self.CART_BADGE)
        if not badge.is_visible():
            return 0
        return int(badge.inner_text())

    def sort_by(self, option: str):
        # option values: 'az', 'za', 'lohi', 'hilo'
        self.page.locator(self.SORT_DROPDOWN).select_option(option)
        logger.debug(f"Sorted by: {option}")

    def go_to_cart(self):
        self.click(self.CART_ICON)

    def logout(self):
        self.click(self.BURGER_MENU)
        self.page.wait_for_selector(self.LOGOUT_LINK, state="visible")
        self.click(self.LOGOUT_LINK)
        logger.info("Logged out")
