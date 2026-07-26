"""
pytest 全局 fixture 配置（Selenium 版）。

与 Playwright 的 pytest-playwright 不同，Selenium 没有现成的浏览器 fixture，
需要我们自己创建 driver。这里做三件事：
    1. driver 工厂：按 settings.BROWSER 启动 chrome/edge/firefox/safari；
    2. 提供页面对象 fixture（login_page / inventory_page），测试拿到即用；
    3. 失败自动截图并附加到 Allure 报告。

浏览器复用策略：本模板用 function 级 driver（每个用例一个全新浏览器），
天然隔离、最简单；如需提速可改成 session 级并在用例间清 cookie（见 README）。
"""
from __future__ import annotations

import allure
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

from config.settings import settings
from pages.login_page import LoginPage


def _make_driver():
    """按 settings.BROWSER 创建 WebDriver。Selenium 4.6+ 自带 Selenium Manager 自动下载驱动。"""
    name = settings.BROWSER
    width, height = settings.VIEWPORT_WIDTH, settings.VIEWPORT_HEIGHT

    if name == "chrome":
        opts = ChromeOptions()
        if settings.HEADLESS:
            opts.add_argument("--headless=new")
        opts.add_argument(f"--window-size={width},{height}")
        driver = webdriver.Chrome(options=opts)
    elif name == "edge":
        opts = EdgeOptions()
        if settings.HEADLESS:
            opts.add_argument("--headless=new")
        opts.add_argument(f"--window-size={width},{height}")
        driver = webdriver.Edge(options=opts)
    elif name == "firefox":
        opts = FirefoxOptions()
        if settings.HEADLESS:
            opts.add_argument("--headless")
        driver = webdriver.Firefox(options=opts)
    elif name == "safari":
        # Safari 不支持无头模式；首次使用需先执行：safaridriver --enable
        driver = webdriver.Safari()
    else:
        raise ValueError(f"不支持的浏览器: {name!r}（可选 chrome/edge/firefox/safari）")

    driver.set_window_size(width, height)
    return driver


@pytest.fixture
def driver():
    """每个用例一个全新浏览器会话，用完自动关闭。"""
    d = _make_driver()
    yield d
    d.quit()


@pytest.fixture
def login_page(driver) -> LoginPage:
    """返回已打开登录页的 LoginPage 对象，测试直接拿来用。"""
    lp = LoginPage(driver)
    lp.open()
    return lp


@pytest.fixture
def inventory_page(login_page):
    """已登录并进入商品列表页，供购物车/商品相关测试复用。"""
    return login_page.login_as_standard_user()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """用例失败时自动截图并附加到 Allure 报告里，方便定位问题。

    - 只在“执行阶段(call)”且失败时截图（setup/teardown 阶段不截）。
    - 从用例已注入的 fixture 里取出 driver 对象来截图。
    """
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        drv = item.funcargs.get("driver")
        if drv is not None:
            try:
                allure.attach(
                    drv.get_screenshot_as_png(),
                    name=f"失败截图-{item.name}",
                    attachment_type=allure.attachment_type.PNG,
                )
            except Exception:
                pass  # 截图失败不影响用例结果本身
