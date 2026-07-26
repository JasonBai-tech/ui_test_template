"""H5 / 混合(Hybrid)App / 小程序 流程测试。

跑通「原生 -> 切 WebView -> 操作 H5 -> 切回原生」这条链路。
运行（需 App 已进入含 H5 的页面，并按 config.yaml 配好 WebView capabilities）：
    PLATFORM=android pytest -m webview
    PLATFORM=ios     pytest -m webview
"""
import pytest

from pages.common.webview_page import WebViewPage
from utils.yaml_reader import read_yaml

DATA = read_yaml("test_data.yaml")


@pytest.mark.webview
class TestWebViewFlow:
    def test_switch_context_and_search(self, driver):
        page = WebViewPage(driver)

        # 1) 进入 H5 前应处于原生上下文
        assert page.current_context() == "NATIVE_APP"

        # 2) 切换到 H5/小程序所在的 WebView 上下文
        ctx = page.enter_h5()
        assert "WEBVIEW" in ctx
        assert page.current_context() == ctx

        # 3) 在 H5 里像操作网页一样执行搜索
        keyword = DATA.get("webview", {}).get("keyword", "appium")
        page.search(keyword)
        assert keyword.lower() in page.first_result_title().lower()

        # 4) 用完切回原生，便于后续原生流程
        page.leave_h5()
        assert page.current_context() == "NATIVE_APP"

    def test_list_available_contexts(self, driver):
        """打印所有上下文，便于调试小程序里多个 WebView 的情况。"""
        page = WebViewPage(driver)
        contexts = page.get_contexts()
        # 至少包含原生上下文
        assert "NATIVE_APP" in contexts
