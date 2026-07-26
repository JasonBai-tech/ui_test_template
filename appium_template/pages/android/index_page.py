"""Android 页面对象（driver：UiAutomator2）—— 由 dump_to_pageobject 自动生成。

Android 定位方式特点（按稳定性从高到低推荐）
------------------------------------------------
1. AppiumBy.ID（resource-id）：对应控件 XML 里的 android:id。
2. AppiumBy.ACCESSIBILITY_ID：对应 content-desc（无障碍描述）。
3. AppiumBy.ANDROID_UIAUTOMATOR：用 UiSelector 表达式，能按 text/class 组合定位。
4. AppiumBy.XPATH：最灵活但最慢、最脆弱，仅在前几种都拿不到时使用。

注意：自动生成的常量名来自 resource-id/文本，建议按业务语义手动重命名，
      并删除无关的系统控件（状态栏、导航栏等）。
"""
from __future__ import annotations

from appium.webdriver.common.appiumby import AppiumBy

from core.base_page import BasePage


class IndexPage(BasePage):
    # 顶部频道 Tab（content-desc 定位）。
    # 注意：频道栏是横向滚动的，一屏只显示部分 Tab；
    #      「广州」等本地频道依赖定位服务，不同设备/账号不一定存在。
    TAB_RECOMMEND = (AppiumBy.ACCESSIBILITY_ID, "推荐")
    TAB_HOT = (AppiumBy.ACCESSIBILITY_ID, "热榜")
    TAB_LOCAL = (AppiumBy.ACCESSIBILITY_ID, "广州")
    TAB_NOVEL = (AppiumBy.ACCESSIBILITY_ID, "小说")
    TAB_DISCOVER = (AppiumBy.ACCESSIBILITY_ID, "发现")
    TAB_VIDEO = (AppiumBy.ACCESSIBILITY_ID, "视频")
    TAB_SPORTS = (AppiumBy.ACCESSIBILITY_ID, "体育")
    TAB_LISTEN = (AppiumBy.ACCESSIBILITY_ID, "畅听")
    # 首页顶部搜索图标（resource-id），用作「已在首页」的稳定标志
    SEARCH_ICON = (AppiumBy.ID, "com.ss.android.article.news:id/search_bar_search_icon")
    # 启动时「个人信息保护指引」弹窗的同意按钮（content-desc）
    PRIVACY_AGREE = (AppiumBy.ACCESSIBILITY_ID, "同意，按钮")

    # 默认要遍历的固定频道（避开「广州」这类不稳定的本地频道）
    DEFAULT_CHANNELS = (TAB_RECOMMEND, TAB_HOT, TAB_VIDEO)

    def dismiss_privacy(self) -> None:
        """处理启动时可能弹出的「个人信息保护指引」同意弹窗：有则点「同意」，无则跳过。

        今日头条首次启动/清数据后会弹此窗，不关会遮住首页。
        """
        if self.find_all(self.PRIVACY_AGREE):
            self.click(self.PRIVACY_AGREE)

    def open_channel(self, locator) -> bool:
        """切换到指定频道。

        为避免频道未展示（横向滚动出可视区）或本地频道缺失导致的
        NoSuchElementError，点击前先用 ``find_all`` 判断该频道是否存在：
        存在则点击并返回 True，不存在则跳过并返回 False。

        用法：``page.open_channel(IndexPage.TAB_VIDEO)``
        """
        if not self.find_all(locator):
            return False
        self.click(locator)
        # 切换后等首页搜索图标重新可见，确保本次切换完成再进行下一步
        self.is_displayed(self.SEARCH_ICON, timeout=5)
        return True

    def browser_index(self, channels=None) -> None:
        """依次切换顶部频道，只点击当前可见的频道，不可见的自动跳过。

        用法：
            page.browser_index()                       # 遍历默认频道
            page.browser_index([IndexPage.TAB_VIDEO])   # 只切到「视频」
        """
        self.dismiss_privacy()   # 先处理可能遮挡首页的启动弹窗
        for tab in (channels or self.DEFAULT_CHANNELS):
            self.open_channel(tab)

    def is_index_in(self) -> bool:
        """通过首页顶部搜索图标是否可见，判断当前是否停留在首页。

        搜索图标在首页顶部始终存在（不受切频道影响），比一时的
        频道标题控件更适合作为「在首页」的判据。

        用法：``assert page.is_index_in()``
        """
        return self.is_displayed(self.SEARCH_ICON)

