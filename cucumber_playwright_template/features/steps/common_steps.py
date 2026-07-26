"""公共步骤：被多个 .feature 复用的步骤放在这里，避免重复注册导致 AmbiguousStep。

Behave 会自动加载 features/steps/ 下的所有 .py，所有步骤共享一个注册表，
因此同一句步骤文本只能定义一次（即使跨文件）。

step 说明：
    @given / @when / @then 分别对应 Gharkin 的 假如(Given)/当(When)/那么(Then)。
    这里统一用 @step —— 它会同时注册到三种类型，任何关键字（含 并且/而且/但是）都能匹配，
    最省心。context 是贯穿一个场景的“上下文对象”，用来在步骤间传递 driver 与页面对象。
"""
from behave import step

from pages.login_page import LoginPage


@step('打开登录页')
def step_open_login(context):
    context.login_page = LoginPage(context.driver)
    context.login_page.open()


@step('已用标准账号登录并进入商品列表页')
def step_logged_in(context):
    """等价于 pytest 的 inventory_page fixture：登录并进入商品列表页。"""
    context.login_page = LoginPage(context.driver)
    context.login_page.open()
    context.inventory_page = context.login_page.login_as_standard_user()


@step('应进入商品列表页')
def step_on_inventory(context):
    assert context.inventory_page.is_loaded(), "登录后未进入商品列表页"
    context.inventory_page.expect_url("inventory.html")
