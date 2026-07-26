"""登录页面对象。对应 https://www.saucedemo.com/ 首页。"""
from __future__ import annotations

from playwright.sync_api import Page

from config.settings import settings
from pages.base_page import BasePage
from pages.inventory_page import InventoryPage


class LoginPage(BasePage):
    # ---- 元素定位符集中放在类顶部，UI 变化只改这里 ----
    USERNAME_INPUT = "#user-name"
    PASSWORD_INPUT = "#password"
    LOGIN_BUTTON = "#login-button"
    ERROR_MESSAGE = "[data-test='error']"

    def __init__(self, page: Page):
        super().__init__(page)

    # ---- 页面行为，测试用例只调用这些语义化方法 ----
    def open(self) -> "LoginPage":
        """打开登录页。"""
        self.goto(settings.BASE_URL)
        return self

    def login(self, username: str, password: str) -> InventoryPage:
        """执行登录，成功后返回下一个页面对象(InventoryPage)。

        返回“下一个页面对象”是 POM 的常见链式写法，让测试更流畅。
        """
        self.fill(self.USERNAME_INPUT, username)
        self.fill(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)
        return InventoryPage(self.page)

    def login_as_standard_user(self) -> InventoryPage:
        """用标准账号登录（最常用，封装成快捷方法）。"""
        return self.login(settings.STANDARD_USER, settings.PASSWORD)

    def login_expecting_failure(self, username: str, password: str) -> "LoginPage":
        """预期登录失败时使用，停留在当前页以便断言错误信息。"""
        self.fill(self.USERNAME_INPUT, username)
        self.fill(self.PASSWORD_INPUT, password)
        self.click(self.LOGIN_BUTTON)
        return self

    def get_error_message(self) -> str:
        """读取登录错误提示文本。"""
        return self.text_of(self.ERROR_MESSAGE)

    def is_error_visible(self) -> bool:
        return self.is_visible(self.ERROR_MESSAGE)
