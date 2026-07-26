package com.saucedemo.steps;

import com.saucedemo.pages.LoginPage;
import com.saucedemo.support.TestContext;
import io.cucumber.java.zh_cn.假如;
import io.cucumber.java.zh_cn.那么;

import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * 公共步骤：被多个 .feature 复用的步骤放在这里（对应 Python 版 common_steps.py）。
 *
 * <p>Cucumber-JVM 里所有步骤定义共享一个全局注册表，同一句步骤文本只能定义一次（即使跨类），
 * 重复定义会报 DuplicateStepDefinitionException。因此公共步骤集中在此。</p>
 *
 * <p>关键点：步骤匹配 <b>只看文本，不看关键字</b>。用 {@code @假如}(Given) 定义的步骤，
 * 在 .feature 里用 当/那么/而且 引用也能匹配。这里选用中文注解与语义对应，纯为可读性。</p>
 *
 * <p>共享状态通过构造器注入的 TestContext 传递（等价于 Behave 的 context）。</p>
 */
public class CommonSteps {

    private final TestContext context;

    public CommonSteps(TestContext context) {
        this.context = context;
    }

    @假如("打开登录页")
    public void openLoginPage() {
        context.loginPage = new LoginPage(context.driver);
        context.loginPage.open();
    }

    /** 等价于 pytest 的 inventory_page fixture：登录并进入商品列表页。 */
    @假如("已用标准账号登录并进入商品列表页")
    public void loggedIn() {
        context.loginPage = new LoginPage(context.driver);
        context.loginPage.open();
        context.inventoryPage = context.loginPage.loginAsStandardUser();
    }

    @那么("应进入商品列表页")
    public void onInventory() {
        assertTrue(context.inventoryPage.isLoaded(), "登录后未进入商品列表页");
        context.inventoryPage.expectUrl("inventory.html");
    }
}
