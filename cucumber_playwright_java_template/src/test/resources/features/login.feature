# language: zh-CN
# 登录模块 —— 对应 Selenium/Playwright 项目里的 test_login.py
# Gherkin 用「特性(功能) + 场景 + 步骤(假如/当/那么)」描述行为，
# 每个步骤由 src/test/java/com/saucedemo/steps/ 下的 Java 方法实现（step definition）。
@login
功能: 登录模块
  作为 SauceDemo 电商用户
  我希望能够登录系统
  以便浏览商品并下单

  @smoke
  场景: 标准账号可成功登录并进入商品列表页
    假如 打开登录页
    当 使用标准账号登录
    那么 应进入商品列表页

  场景: 被锁定账号登录应提示错误
    假如 打开登录页
    当 使用被锁定账号登录
    那么 应看到登录错误提示包含 "locked out"

  # 场景大纲(Scenario Outline) = 参数化，对应 JUnit 的 @ParameterizedTest
  # <占位符> 会被 例子 表格里的每一行依次替换，跑成多条用例。
  场景大纲: 非法输入应给出对应错误提示
    假如 打开登录页
    当 使用用户名 "<username>" 密码 "<password>" 登录
    那么 应看到登录错误提示包含 "<keyword>"

    例子:
      | username      | password      | keyword              |
      |               | secret_sauce  | Username is required |
      | standard_user |               | Password is required |
      | wrong_user    | wrong_pass    | do not match         |
