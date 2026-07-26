"""购物车页面对象（Selenium 版）。对应 /cart.html。"""
from __future__ import annotations

from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage


class CartPage(BasePage):
    # ---- 元素定位符 ----
    CART_ITEM = ".cart_item"                    # 购物车中的每一项
    ITEM_NAME = ".inventory_item_name"          # 商品名
    CONTINUE_SHOPPING = "[data-test='continue-shopping']"
    CHECKOUT_BUTTON = "[data-test='checkout']"

    def __init__(self, driver: WebDriver):
        super().__init__(driver)

    def is_loaded(self) -> bool:
        return "cart.html" in self.get_url()

    def item_count(self) -> int:
        """购物车内商品条目数。"""
        return self.count(self.CART_ITEM)

    def item_names(self) -> list[str]:
        """购物车内所有商品名称。"""
        return self.all_texts(self.ITEM_NAME)

    def contains(self, item_name: str) -> bool:
        """购物车是否包含某商品。"""
        return item_name in self.item_names()

    def continue_shopping(self):
        """返回商品列表页。"""
        from pages.inventory_page import InventoryPage
        self.click(self.CONTINUE_SHOPPING)
        return InventoryPage(self.driver)
