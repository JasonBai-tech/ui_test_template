"""购物车模块步骤定义 —— 对应 cart.feature。"""
from behave import step


@step('进入购物车页面')
def step_open_cart(context):
    context.cart_page = context.inventory_page.open_cart()


@step('购物车应处于购物车页')
def step_on_cart(context):
    assert context.cart_page.is_loaded(), "未进入购物车页"


@step('购物车条目数应为 {count:d}')
def step_cart_item_count(context, count):
    assert context.cart_page.item_count() == count


@step('购物车应包含商品 "{item}"')
def step_cart_contains(context, item):
    assert context.cart_page.contains(item), f"购物车不包含商品: {item}"


@step('点击继续购物')
def step_continue_shopping(context):
    context.inventory_page = context.cart_page.continue_shopping()


@step('应回到商品列表页')
def step_back_to_inventory(context):
    assert context.inventory_page.is_loaded(), "未回到商品列表页"
