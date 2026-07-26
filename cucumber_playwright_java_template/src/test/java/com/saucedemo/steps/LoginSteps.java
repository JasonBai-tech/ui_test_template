package com.saucedemo.steps;

import com.saucedemo.config.Settings;
import com.saucedemo.support.TestContext;
import io.cucumber.java.zh_cn.当;
import io.cucumber.java.zh_cn.那么;

import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * 登录模块步骤定义 —— 对应 login.feature（Python 版 login_steps.py）。
 *
 * <p>注意场景大纲里 username/password 可能为空字符串。Cucumber 的 {@code {string}} 参数类型
 * 天然支持匹配空的双引号 {@code ""}，因此这里 <b>无需</b> 像 Behave 那样切换正则匹配器。</p>
 */
public class LoginSteps {

    private final TestContext context;

    public LoginSteps(TestContext context) {
        this.context = context;
    }

    @当("使用标准账号登录")
    public void loginStandard() {
        context.inventoryPage = context.loginPage.loginAsStandardUser();
    }

    @当("使用被锁定账号登录")
    public void loginLocked() {
        context.loginPage.loginExpectingFailure(Settings.LOCKED_USER, Settings.PASSWORD);
    }

    @当("使用用户名 {string} 密码 {string} 登录")
    public void loginWith(String username, String password) {
        context.loginPage.loginExpectingFailure(username, password);
    }

    @那么("应看到登录错误提示包含 {string}")
    public void errorContains(String keyword) {
        assertTrue(context.loginPage.isErrorVisible(), "未出现错误提示");
        String actual = context.loginPage.getErrorMessage();
        assertTrue(actual.toLowerCase().contains(keyword.toLowerCase()),
                "错误提示 '" + actual + "' 不包含 '" + keyword + "'");
    }
}
