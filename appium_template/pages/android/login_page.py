"""Android 登录页对象（driver：UiAutomator2）。

Android 定位方式特点（按稳定性从高到低推荐）
------------------------------------------------
1. AppiumBy.ID（resource-id）：对应控件 XML 里的 android:id。
   - 特点：最常用、性能好；值形如「包名:id/控件名」。
   - 注意：不同页面可能出现 id 重复，且 App 改版后 id 可能变化。
2. AppiumBy.ACCESSIBILITY_ID：对应 content-desc（无障碍描述）。
   - 特点：跨平台语义一致、稳定，推荐让开发给关键控件加上。
3. AppiumBy.ANDROID_UIAUTOMATOR：用 UiSelector 表达式，能按 text/class 组合定位。
   - 特点：最灵活，但写法偏复杂，性能略低。
   - 例：(AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("登录")')
4. AppiumBy.XPATH：最灵活但最慢、最脆弱，仅在前几种都拿不到时使用。

用法举例
--------
    from pages.android.login_page import LoginPage

    page = LoginPage(driver)
    page.login("alice", "123456")
    assert page.is_logged_in()
"""
from __future__ import annotations

from appium.webdriver.common.appiumby import AppiumBy

from core.base_page import BasePage


class LoginPage(BasePage):
    # 用户名输入框：用 resource-id 定位，值 = 包名:id/控件名，稳定且高效
    USERNAME = (AppiumBy.ID, "com.example.app:id/et_username")
    # 密码输入框：同样用 resource-id
    PASSWORD = (AppiumBy.ID, "com.example.app:id/et_password")
    # 登录按钮：resource-id 定位，点击前 BasePage 会等待其变为可点击
    LOGIN_BTN = (AppiumBy.ID, "com.example.app:id/btn_login")
    # 错误提示文本：用于读取登录失败时的报错内容
    ERROR_MSG = (AppiumBy.ID, "com.example.app:id/tv_error")
    # 首页标题：用 content-desc（无障碍 id）定位，作为「登录成功」的判断标志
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
