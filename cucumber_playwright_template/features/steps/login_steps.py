"""登录模块步骤定义 —— 对应 login.feature。"""
from behave import step, use_step_matcher

from config.settings import settings


@step('使用标准账号登录')
def step_login_standard(context):
    context.inventory_page = context.login_page.login_as_standard_user()


@step('使用被锁定账号登录')
def step_login_locked(context):
    context.login_page.login_expecting_failure(settings.LOCKED_USER, settings.PASSWORD)


# 场景大纲里 username/password 可能为空字符串；parse 匹配器的 {field} 不匹配空串，
# 因此这一步改用正则匹配器（"re"），用 [^"]* 允许引号内为空。
use_step_matcher("re")


@step('使用用户名 "(?P<username>[^"]*)" 密码 "(?P<password>[^"]*)" 登录')
def step_login_with(context, username, password):
    context.login_page.login_expecting_failure(username, password)


# 用完立刻切回默认的 parse 匹配器，避免影响后续步骤定义。
use_step_matcher("parse")


@step('应看到登录错误提示包含 "{keyword}"')
def step_error_contains(context, keyword):
    assert context.login_page.is_error_visible(), "未出现错误提示"
    actual = context.login_page.get_error_message()
    assert keyword.lower() in actual.lower(), f"错误提示 {actual!r} 不包含 {keyword!r}"
