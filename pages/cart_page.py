from playwright.sync_api import Page
from pages.base_page import BasePage
from utils.logger import get_logger

logger = get_logger(__name__)


class CartPage(BasePage):
    CART_ITEMS = ".cart_item"
    ITEM_NAME = ".inventory_item_name"
    ITEM_PRICE = ".inventory_item_price"
    REMOVE_BUTTON = "button[id^='remove']"
    CONTINUE_SHOPPING = "[data-test='continue-shopping']"
    CHECKOUT_BUTTON = "[data-test='checkout']"

    # Checkout step 1
    FIRST_NAME_INPUT = "[data-test='firstName']"
    LAST_NAME_INPUT = "[data-test='lastName']"
    POSTAL_CODE_INPUT = "[data-test='postalCode']"
    CONTINUE_BUTTON = "[data-test='continue']"

    # Checkout step 2
    FINISH_BUTTON = "[data-test='finish']"
    SUMMARY_TOTAL = ".summary_total_label"

    # Checkout complete
    COMPLETE_HEADER = ".complete-header"

    def __init__(self, page: Page):
        super().__init__(page)

    def get_cart_item_names(self) -> list[str]:
        return self.page.locator(self.ITEM_NAME).all_inner_texts()

    def get_cart_item_count(self) -> int:
        return self.page.locator(self.CART_ITEMS).count()

    def remove_item(self, item_name: str):
        item = self.page.locator(self.CART_ITEMS).filter(has_text=item_name)
        item.locator(self.REMOVE_BUTTON).click()
        logger.info(f"Removed from cart: {item_name}")

    def proceed_to_checkout(self):
        self.click(self.CHECKOUT_BUTTON)

    def fill_checkout_info(self, first_name: str, last_name: str, postal_code: str):
        self.fill(self.FIRST_NAME_INPUT, first_name)
        self.fill(self.LAST_NAME_INPUT, last_name)
        self.fill(self.POSTAL_CODE_INPUT, postal_code)
        self.click(self.CONTINUE_BUTTON)

    def get_total_price(self) -> str:
        return self.get_text(self.SUMMARY_TOTAL)

    def finish_order(self):
        self.click(self.FINISH_BUTTON)

    def get_confirmation_message(self) -> str:
        return self.get_text(self.COMPLETE_HEADER)

    def continue_shopping(self):
        self.click(self.CONTINUE_SHOPPING)
