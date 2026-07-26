# language: zh-CN
# 商品列表模块 —— 对应 test_inventory.py
@inventory
功能: 商品列表模块
  作为已登录用户
  我希望浏览、加入购物车并排序商品

  # 背景(Background)：每个场景执行前都会先跑一遍，等价于 pytest 的 inventory_page fixture
  背景:
    假如 已用标准账号登录并进入商品列表页

  场景: 列表默认展示 6 个商品
    那么 商品数量应为 6

  场景: 加入 1 个商品后购物车角标显示 1
    当 将商品 "Sauce Labs Backpack" 加入购物车
    那么 购物车角标应为 1

  场景: 加入多个商品角标数量累加
    当 将商品 "Sauce Labs Backpack" 加入购物车
    而且 将商品 "Sauce Labs Bike Light" 加入购物车
    那么 购物车角标应为 2

  场景: 按名称 Z→A 排序后列表应为倒序
    当 选择排序方式 "za"
    那么 商品名称应按倒序排列
