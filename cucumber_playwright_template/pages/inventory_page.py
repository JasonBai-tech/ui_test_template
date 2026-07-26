"""商品列表页面对象（Selenium 版）。登录成功后进入 /inventory.html。"""
from __future__ import annotations

from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage


class InventoryPage(BasePage):
    # ---- 元素定位符 ----
    TITLE = ".title"                                       # 页面标题 "Products"
    INVENTORY_ITEM = ".inventory_item"                     # 单个商品卡片
    ITEM_NAME = ".inventory_item_name"                     # 商品名
    CART_BADGE = ".shopping_cart_badge"                    # 购物车角标数字
    CART_LINK = ".shopping_cart_link"                      # 购物车入口
    SORT_DROPDOWN = "[data-test='product-sort-container']"  # 排序下拉框

    def __init__(self, driver: WebDriver):
        super().__init__(driver)

    def is_loaded(self) -> bool:
        """通过 URL 判断是否已进入商品列表页。"""
        return "inventory.html" in self.get_url()

    def product_count(self) -> int:
        """当前展示的商品数量。"""
        return self.count(self.INVENTORY_ITEM)

    def add_item_to_cart(self, item_name: str) -> "InventoryPage":
        """把指定商品加入购物车。

        技巧：SauceDemo 的每个「Add to cart」按钮 id 是根据商品名生成的，
        例如 add-to-cart-sauce-labs-backpack。这里演示动态定位。
        """
        item_id = item_name.lower().replace(" ", "-")
        self.click(f"[data-test='add-to-cart-{item_id}']")
        return self

    def cart_count(self) -> int:
        """读取购物车角标数字；为空时返回 0。"""
        if self.is_visible(self.CART_BADGE):
            return int(self.text_of(self.CART_BADGE))
        return 0

    def open_cart(self):
        """进入购物车页面，返回 CartPage 对象。"""
        from pages.cart_page import CartPage  # 延迟导入避免循环引用
        self.click(self.CART_LINK)
        return CartPage(self.driver)

    def sort_by(self, value: str) -> "InventoryPage":
        """按下拉框排序。value 可选：az / za / lohi / hilo"""
        self.select_option(self.SORT_DROPDOWN, value)
        return self

    def all_product_names(self) -> list[str]:
        """返回所有商品名称列表。"""
        return self.all_texts(self.ITEM_NAME)
