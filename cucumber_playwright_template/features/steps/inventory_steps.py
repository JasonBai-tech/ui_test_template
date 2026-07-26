"""商品列表模块步骤定义 —— 对应 inventory.feature 和 highlight_demo.feature。

其中「将商品加入购物车」等步骤也被 cart.feature 复用（步骤全局共享）。
"""
from behave import step


@step('商品数量应为 {count:d}')
def step_product_count(context, count):
    assert context.inventory_page.product_count() == count


@step('将商品 "{item}" 加入购物车')
def step_add_to_cart(context, item):
    context.inventory_page.add_item_to_cart(item)


@step('购物车角标应为 {count:d}')
def step_cart_badge(context, count):
    assert context.inventory_page.cart_count() == count


@step('选择排序方式 "{value}"')
def step_sort_by(context, value):
    context.inventory_page.sort_by(value)


@step('商品名称应按倒序排列')
def step_sorted_desc(context):
    names = context.inventory_page.all_product_names()
    assert names == sorted(names, reverse=True), f"商品名称未按倒序排列: {names}"


@step('按文本 "{text}" 过滤商品卡片应恰好匹配 {count:d} 张')
def step_filter_by_text(context, text, count):
    matched = context.inventory_page.count_has_text(".inventory_item", text)
    assert matched == count, f"按文本 {text!r} 过滤到 {matched} 张，期望 {count} 张"
