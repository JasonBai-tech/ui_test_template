"""iOS 登录页对象（driver：XCUITest）。

iOS 定位方式特点（按稳定性从高到低推荐）
------------------------------------------------
1. AppiumBy.ACCESSIBILITY_ID：对应 App 代码里设置的 accessibilityIdentifier。
   - 特点：iOS 上最推荐、最稳定，不受界面文案/语言变化影响；需开发提前埋好。
2. AppiumBy.IOS_PREDICATE_STRING：谓词字符串，按属性组合匹配。
   - 特点：查询能力强、性能较好。
   - 例：(AppiumBy.IOS_PREDICATE_STRING, 'label == "登录" AND type == "XCUIElementTypeButton"')
3. AppiumBy.IOS_CLASS_CHAIN：类似简化版 XPath，专为 XCUITest 优化。
   - 特点：比 XPath 快很多，适合按层级定位。
   - 例：(AppiumBy.IOS_CLASS_CHAIN, '**/XCUIElementTypeButton[`label == "登录"`]')
4. AppiumBy.XPATH：最灵活但最慢，能不用就不用。

说明：iOS 没有 Android 的 resource-id，因此优先用 accessibility id。

用法举例
--------
    from pages.ios.login_page import LoginPage

    page = LoginPage(driver)
    page.login("alice", "123456")
    assert page.is_logged_in()
"""
from __future__ import annotations

from appium.webdriver.common.appiumby import AppiumBy

from core.base_page import BasePage


class LoginPage(BasePage):
    # 用户名输入框：用 accessibility id（accessibilityIdentifier）定位，iOS 最稳
    USERNAME = (AppiumBy.ACCESSIBILITY_ID, "username_field")
    # 密码输入框：同样用 accessibility id
    PASSWORD = (AppiumBy.ACCESSIBILITY_ID, "password_field")
    # 登录按钮：accessibility id 定位，点击前会等待其可点击
    LOGIN_BTN = (AppiumBy.ACCESSIBILITY_ID, "login_button")
    # 错误提示文本：登录失败时读取其内容
    ERROR_MSG = (AppiumBy.ACCESSIBILITY_ID, "error_label")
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
