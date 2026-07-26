# language: zh-CN
# 购物车模块 —— 对应 test_cart.py，演示跨页面对象的端到端流程
@cart
功能: 购物车模块
  作为已登录用户
  我希望把商品加入购物车并查看

  背景:
    假如 已用标准账号登录并进入商品列表页

  场景: 加入商品后购物车能看到该商品
    当 将商品 "Sauce Labs Backpack" 加入购物车
    而且 进入购物车页面
    那么 购物车应处于购物车页
    而且 购物车条目数应为 1
    而且 购物车应包含商品 "Sauce Labs Backpack"

  场景: 点击 Continue Shopping 返回商品列表页
    当 将商品 "Sauce Labs Bike Light" 加入购物车
    而且 进入购物车页面
    而且 点击继续购物
    那么 应回到商品列表页
