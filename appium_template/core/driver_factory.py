"""Driver 工厂：根据当前平台创建对应的 Appium driver。

职责说明
--------
- 全框架只有这里直接与 Appium Server 通信，页面对象和测试都不关心会话怎么建立。
- 不同平台使用不同的 ``Options`` 类，这样各平台的 capabilities 才能被正确校验：
  * Android  -> UiAutomator2Options
  * iOS      -> XCUITestOptions
  * HarmonyOS-> 通用 AppiumOptions（鸿蒙 driver 暂无官方专用 Options 类）

用法举例
--------
    from core.driver_factory import create_driver

    # 1) 使用 config.yaml 里的 platform
    driver = create_driver()

    # 2) 显式指定平台（会覆盖配置）
    driver = create_driver("ios")

    # 3) 用完记得退出会话
    driver.quit()
"""
from __future__ import annotations

from typing import Any, Dict

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.options.ios import XCUITestOptions
from appium.options.common.base import AppiumOptions

from config import settings
from utils.logger import get_logger

logger = get_logger("driver")


def _build_options(platform: str, caps: Dict[str, Any]) -> AppiumOptions:
    """把原始的 capabilities 字典包装成对应平台的 Options 对象。

    这样做的好处：Options 类会对该平台特有的 capability 做校验和补全，
    比手动传 dict 更安全。
    """
    if platform == "android":
        options = UiAutomator2Options()
    elif platform == "ios":
        options = XCUITestOptions()
    else:  # harmony 及未来可能的自定义 driver 使用通用 Options
        options = AppiumOptions()
    options.load_capabilities(caps)
    return options


def create_driver(platform: str | None = None) -> webdriver.Remote:
    """创建并返回一个已连接的 Appium ``Remote`` driver。

    参数 platform 为空时，取 config.yaml（或 PLATFORM 环境变量）里的平台。
    用法：``driver = create_driver()`` 或 ``create_driver("android")``
    """
    platform = (platform or settings.get_platform()).lower()
    caps = settings.get_capabilities(platform)
    url = settings.get_appium_url()

    logger.info("Starting %s session on %s", platform, url)
    logger.info("Capabilities: %s", caps)

    options = _build_options(platform, caps)
    driver = webdriver.Remote(command_executor=url, options=options)

    # 隐式等待：查找元素时的全局兜底等待，来自 config.yaml 的 timeouts.implicit
    implicit = settings.get_timeouts().get("implicit", 10)
    driver.implicitly_wait(implicit)
    logger.info("Session created: %s", driver.session_id)
    return driver
