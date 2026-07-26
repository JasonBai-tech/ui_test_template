# language: zh-CN
# 演示/调试 —— 对应 test_highlight_demo.py
# 有头 + 慢放运行可肉眼看到操作元素时自动画的红框：
#     ./run.sh -f src/test/resources/features/highlight_demo.feature
# 关闭高亮（如 CI 全速跑）：
#     ./run.sh -f src/test/resources/features/highlight_demo.feature --no-highlight --slowmo 0
@demo
功能: 演示与调试
  演示自动高亮与包含文本定位，脚本里无需手写 highlight

  场景: 登录流程自动高亮，脚本无需手写 highlight
    假如 打开登录页
    当 使用标准账号登录
    那么 应进入商品列表页

  场景: 在多个商品卡片中按文本定位 Backpack
    假如 已用标准账号登录并进入商品列表页
    那么 按文本 "Backpack" 过滤商品卡片应恰好匹配 1 张
