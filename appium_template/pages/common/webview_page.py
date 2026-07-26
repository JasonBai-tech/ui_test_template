"""H5 / 混合(Hybrid)App / 小程序 页面对象示例。

与原生页面的唯一区别：这里的元素都在 WebView 上下文里，
因此定位符改用 selenium 的 By（CSS_SELECTOR / XPATH 等），
而不是 AppiumBy.ID / ACCESSIBILITY_ID。

典型使用流程
------------
    from pages.common.webview_page import WebViewPage

    page = WebViewPage(driver)
    page.enter_h5()                 # 1) 从原生切到 H5/小程序的 WebView 上下文
    page.search("appium")           # 2) 像操作网页一样操作 H5
    page.leave_h5()                 # 3) 用完切回原生，继续原生流程

关于「小程序」
--------------
微信/支付宝小程序本质是跑在宿主 App 内的 WebView（Android 多为 X5 内核，
iOS 为 WKWebView）。自动化要点：
  1) capabilities 需开启 WebView 支持并配好 chromedriver（见 config/config.yaml
     里的 hybrid/小程序注释）；
  2) 小程序可能存在多个 WebView 上下文，用 get_contexts() 打印后，用
     switch_to_webview("具体上下文名") 精确切换；
  3) 切进去之后，定位/点击/输入与普通 H5 完全一致。
"""
from __future__ import annotations

from selenium.webdriver.common.by import By

from core.base_page import BasePage


class WebViewPage(BasePage):
    # 注意：以下是 Web 定位符（By.*），只有在 WebView 上下文里才有效
    SEARCH_INPUT = (By.CSS_SELECTOR, "input#search")
    SEARCH_BTN = (By.CSS_SELECTOR, "button.search-btn")
    RESULT_TITLE = (By.CSS_SELECTOR, ".result .title")

    def enter_h5(self, context_name: str | None = None) -> str:
        """切换到 H5/小程序所在的 WebView 上下文。

        输入
            context_name (str | None): 指定上下文名；None 时自动选第一个 WebView。
        输出
            -> str: 实际切换到的上下文名。
        示例
            page.enter_h5()
        """
        return self.switch_to_webview(context_name)

    def leave_h5(self) -> None:
        """切回原生上下文（H5 操作完成后调用）。

        输入
            无。
        输出
            -> None。
        示例
            page.leave_h5()
        """
        self.switch_to_native()

    def search(self, keyword: str) -> None:
        """在 H5 页面里执行一次搜索。

        输入
            keyword (str): 搜索关键词，如 "appium"。
        输出
            -> None。
        示例
            page.search("appium")
        """
        self.input_text(self.SEARCH_INPUT, keyword)
        self.click(self.SEARCH_BTN)

    def first_result_title(self) -> str:
        """读取第一条搜索结果的标题文本。

        输入
            无。
        输出
            -> str: 结果标题文本。
        示例
            assert "appium" in page.first_result_title().lower()
        """
        return self.get_text(self.RESULT_TITLE)
