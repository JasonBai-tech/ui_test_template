"""登录相关测试用例。演示 POM + Playwright 断言 + Allure 注解。

Allure 常用注解说明：
    @allure.epic     最大粒度：产品线/大模块
    @allure.feature  功能模块（报告里按它分组）
    @allure.story    用户故事/子功能
    @allure.title    用例在报告里显示的标题（支持 {参数} 占位）
    @allure.severity 严重级别：BLOCKER/CRITICAL/NORMAL/MINOR/TRIVIAL
    allure.step(...) 步骤（with 语句包裹，报告里展示每一步）
"""
import allure
import pytest

from config.settings import settings
from playwright.sync_api import expect


@allure.epic("SauceDemo 电商")
@allure.feature("登录模块")
class TestLogin:
    @allure.story("登录成功")
    @allure.title("标准账号可成功登录并进入商品列表页")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_login_success(self, login_page):
        """标准账号应能成功登录并进入商品列表页。"""
        with allure.step("使用标准账号登录"):
            inventory = login_page.login_as_standard_user()
        with allure.step("校验已跳转到商品列表页"):
            assert inventory.is_loaded(), "登录后未进入商品列表页"
            expect(inventory.page).to_have_url(f"{settings.BASE_URL}/inventory.html")

    @allure.story("登录失败")
    @allure.title("被锁定账号登录应提示错误")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_login_locked_user(self, login_page):
        """被锁定账号应登录失败并提示错误。"""
        with allure.step("使用被锁定账号登录"):
            login_page.login_expecting_failure(settings.LOCKED_USER, settings.PASSWORD)
        with allure.step("校验错误提示包含 locked out"):
            assert login_page.is_error_visible()
            assert "locked out" in login_page.get_error_message().lower()

    @allure.story("登录失败")
    @allure.title("非法输入 [{username}/{password}] 应提示: {keyword}")
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.parametrize(
        "username, password, keyword",
        [
            ("", "secret_sauce", "Username is required"),
            ("standard_user", "", "Password is required"),
            ("wrong_user", "wrong_pass", "do not match"),
        ],
    )
    def test_login_invalid_inputs(self, login_page, username, password, keyword):
        """参数化：多种非法输入都应给出对应错误提示。"""
        with allure.step(f"输入用户名={username!r} 密码={password!r} 并提交"):
            login_page.login_expecting_failure(username, password)
        with allure.step(f"校验错误提示包含: {keyword}"):
            assert keyword in login_page.get_error_message()
