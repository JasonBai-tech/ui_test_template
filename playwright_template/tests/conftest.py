"""
pytest 全局 fixture 配置。

pytest-playwright 已经内置提供了这些 fixture（无需自己创建浏览器）：
    - playwright   : Playwright 实例
    - browser      : 浏览器实例（整个 session 复用）
    - context      : BrowserContext（每个测试独立，相当于一个隔离的“无痕窗口”）
    - page         : Page（每个测试独立的标签页），最常用

我们在这里做两件事：
    1. 用 browser_context_args 统一 context 配置（viewport、baseURL、录像等）
    2. 提供页面对象 fixture，让测试拿到即用的 login_page
"""
import pytest
import allure

from config.settings import settings
from pages.login_page import LoginPage


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args, browser_name):
    """覆盖浏览器启动参数：控制有头/无头、放慢速度（便于调试）。

    channel 仅对 chromium 引擎有效（chrome / msedge）；firefox、webkit(Safari)
    不支持 channel，因此这里根据 browser_name 判断，避免传给它们导致启动失败。
    浏览器引擎本身由 pytest 的 --browser 参数决定（chromium / firefox / webkit）。
    """
    args = {
        **browser_type_launch_args,
        "headless": settings.HEADLESS,
        "slow_mo": settings.SLOW_MO,
    }
    if browser_name == "chromium" and settings.BROWSER_CHANNEL:
        args["channel"] = settings.BROWSER_CHANNEL
    return args


@pytest.fixture
def browser_context_args(browser_context_args):
    """覆盖 BrowserContext 参数：设置窗口大小、baseURL 等。

    viewport 即“网页可视区域”大小（宽×高，像素），可通过环境变量
    VIEWPORT_WIDTH / VIEWPORT_HEIGHT 或 run.py 的 --window 1920x1080 自定义。
    """
    return {
        **browser_context_args,
        "viewport": {"width": settings.VIEWPORT_WIDTH, "height": settings.VIEWPORT_HEIGHT},
        "base_url": settings.BASE_URL,
    }


@pytest.fixture
def login_page(page) -> LoginPage:
    """返回已打开登录页的 LoginPage 对象，测试直接拿来用。"""
    lp = LoginPage(page)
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
    - 从用例已注入的 fixture 里取出 page 对象来截图。
    """
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page is not None:
            try:
                allure.attach(
                    page.screenshot(full_page=True),
                    name=f"失败截图-{item.name}",
                    attachment_type=allure.attachment_type.PNG,
                )
            except Exception:
                pass  # 截图失败不影响用例结果本身
