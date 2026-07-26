"""
Behave 全局钩子（相当于 pytest 的 conftest.py + fixture）。

Behave 的生命周期钩子按粒度从大到小：
    before_all / after_all           整轮测试前后各执行一次
    before_feature / after_feature   每个 .feature 前后
    before_scenario / after_scenario 每个场景前后（本项目在这里建/关浏览器）
    before_step / after_step         每个步骤前后

与 Playwright 的 pytest-playwright 不同，Selenium 没有现成浏览器 fixture，
需要我们自己创建 driver。这里做三件事：
    1. driver 工厂：按 settings.BROWSER 启动 chrome/edge/firefox/safari；
    2. 每个场景开始前创建全新 driver（隔离、最简单），存到 context.driver；
    3. 场景失败时自动截图并附加到 Allure 报告，结束后关闭浏览器。

浏览器复用策略：本模板用 scenario 级 driver（每个场景一个全新浏览器），
天然隔离；如需提速可改成 before_all 建一次、after_all 关（见 README）。
"""
from __future__ import annotations

import sys
from pathlib import Path

# 让 config / pages / utils 可被 import（把项目根目录加入 sys.path）。
# environment.py 在 features/ 下，根目录是它的上一级。
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import allure
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

from config.settings import settings
from utils.logger import get_logger

log = get_logger()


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


def before_scenario(context, scenario):
    """每个场景开始前：创建全新浏览器会话，挂到 context 上供步骤使用。"""
    log.info(f"开始场景: {scenario.name}")
    context.driver = _make_driver()
    # 页面对象在步骤里按需创建；这里先置空占位，方便步骤间传递。
    context.login_page = None
    context.inventory_page = None
    context.cart_page = None


def after_scenario(context, scenario):
    """每个场景结束后：失败则截图并附加到 Allure 报告，然后关闭浏览器。"""
    driver = getattr(context, "driver", None)
    if driver is not None:
        if scenario.status == "failed":
            try:
                allure.attach(
                    driver.get_screenshot_as_png(),
                    name=f"失败截图-{scenario.name}",
                    attachment_type=allure.attachment_type.PNG,
                )
            except Exception:
                pass  # 截图失败不影响用例结果本身
        driver.quit()
