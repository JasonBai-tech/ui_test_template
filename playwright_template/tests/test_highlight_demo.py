"""自动高亮演示：无需在脚本里写 highlight，操作元素时会自动画红框。

有头 + 慢放运行可肉眼看到红框（默认已开启显示窗口/慢放/高亮）：
    python run.py tests/test_highlight_demo.py

关闭高亮（如 CI 全速跑）：
    python run.py tests/test_highlight_demo.py --no-highlight --slowmo 0
"""
import allure


@allure.epic("SauceDemo 电商")
@allure.feature("演示/调试")
class TestHighlightDemo:
    @allure.story("自动高亮")
    @allure.title("登录流程自动高亮，脚本无需手写 highlight")
    @allure.severity(allure.severity_level.TRIVIAL)
    def test_auto_highlight_on_login(self, login_page):
        """登录流程：fill/click 会自动高亮，脚本里不写任何 highlight。"""
        with allure.step("使用标准账号登录（观察自动红框）"):
            inventory = login_page.login_as_standard_user()
        with allure.step("校验进入商品列表页"):
            assert inventory.is_loaded()

    @allure.story("包含文本定位")
    @allure.title("在多个商品卡片中按文本定位 Backpack")
    @allure.severity(allure.severity_level.TRIVIAL)
    def test_locator_has_text(self, inventory_page):
        """演示 contains 类定位：在多个商品卡片中按文本找到 Backpack 那一张。"""
        with allure.step("按文本 Backpack 过滤商品卡片"):
            card = inventory_page.locator_has_text(".inventory_item", "Backpack")
        with allure.step("校验恰好匹配 1 张卡片"):
            assert card.count() == 1
