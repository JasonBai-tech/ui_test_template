"""HarmonyOS 登录页对象（鸿蒙）。

HarmonyOS 定位方式特点
------------------------------------------------
鸿蒙的 Appium driver 定位方式与 Android 比较接近，主要依赖 ArkUI 组件的属性：
1. AppiumBy.ACCESSIBILITY_ID：对应 ArkUI 组件的 id/无障碍标识。
   - 特点：最推荐、最稳定，需在 .ets 里通过 .id("xxx") 给组件设置好。
2. AppiumBy.ID：部分 driver 版本支持按组件 id 定位。
3. AppiumBy.XPATH：按控件树层级定位，灵活但慢，作为兜底。

注意：鸿蒙 driver 仍在演进，不同版本支持的定位策略可能不同；
     建议把定位符集中放在本类里，后续按实际 driver 能力统一调整。

用法举例
--------
    from pages.harmony.login_page import LoginPage

    page = LoginPage(driver)
    page.login("alice", "123456")
    assert page.is_logged_in()
"""
from __future__ import annotations

from appium.webdriver.common.appiumby import AppiumBy

from core.base_page import BasePage


class LoginPage(BasePage):
    # 用户名输入框：用 accessibility id 定位（对应 ArkUI 组件 .id("username")）
    USERNAME = (AppiumBy.ACCESSIBILITY_ID, "username")
    # 密码输入框：同样用 accessibility id
    PASSWORD = (AppiumBy.ACCESSIBILITY_ID, "password")
    # 登录按钮：accessibility id 定位，点击前会等待其可点击
    LOGIN_BTN = (AppiumBy.ACCESSIBILITY_ID, "login")
    # 错误提示文本：登录失败时读取其内容
    ERROR_MSG = (AppiumBy.ACCESSIBILITY_ID, "error")
    # 首页标题：作为「登录成功」的判断标志
    HOME_TITLE = (AppiumBy.ACCESSIBILITY_ID, "home_title")

    def login(self, username: str, password: str) -> None:
        """输入账号密码并点击登录。

        用法：``page.login("alice", "123456")``
        """
        self.input_text(self.USERNAME, username)
        self.input_text(self.PASSWORD, password)
        self.click(self.LOGIN_BTN)

    def is_logged_in(self) -> bool:
        """通过首页标题是否可见来判断是否登录成功。

        用法：``assert page.is_logged_in()``
        """
        return self.is_displayed(self.HOME_TITLE)

    def error_message(self) -> str:
        """读取登录失败时的错误提示文本。

        用法：``assert "密码错误" in page.error_message()``
        """
        return self.get_text(self.ERROR_MSG)
