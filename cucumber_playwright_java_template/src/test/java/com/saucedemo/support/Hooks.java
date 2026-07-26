package com.saucedemo.support;

import com.saucedemo.utils.LogUtil;
import io.cucumber.java.After;
import io.cucumber.java.Before;
import io.cucumber.java.Scenario;
import io.qameta.allure.Allure;
import org.openqa.selenium.OutputType;
import org.openqa.selenium.TakesScreenshot;
import org.openqa.selenium.WebDriver;
import org.slf4j.Logger;

import java.io.ByteArrayInputStream;

/**
 * Cucumber 全局钩子 —— 对应 Python 版 features/environment.py（相当于 pytest 的 conftest）。
 *
 * <p>Cucumber-JVM 的生命周期钩子：</p>
 * <ul>
 *   <li>{@code @Before} / {@code @After}          每个场景前后（本项目在这里建/关浏览器）；</li>
 *   <li>{@code @BeforeStep} / {@code @AfterStep}   每个步骤前后；</li>
 *   <li>{@code @BeforeAll} / {@code @AfterAll}     整轮测试前后（静态方法）。</li>
 * </ul>
 *
 * <p>浏览器复用策略：本模板用 <b>场景级 driver</b>（每个场景一个全新浏览器），天然隔离；
 * 如需提速可改成 {@code @BeforeAll} 建一次、{@code @AfterAll} 关。</p>
 *
 * <p>钩子通过构造器注入拿到与步骤类同一个 TestContext（PicoContainer 保证同场景同实例）。</p>
 */
public class Hooks {

    private static final Logger log = LogUtil.get();
    private final TestContext context;

    public Hooks(TestContext context) {
        this.context = context;
    }

    /** 每个场景开始前：创建全新浏览器会话，挂到 context 上供步骤使用。 */
    @Before
    public void beforeScenario(Scenario scenario) {
        log.info("开始场景: {}", scenario.getName());
        context.driver = DriverFactory.createDriver();
        // 页面对象在步骤里按需创建；这里先置空占位。
        context.loginPage = null;
        context.inventoryPage = null;
        context.cartPage = null;
    }

    /** 每个场景结束后：失败则截图并附加到 Allure 报告，然后关闭浏览器。 */
    @After
    public void afterScenario(Scenario scenario) {
        WebDriver driver = context.driver;
        if (driver != null) {
            if (scenario.isFailed()) {
                try {
                    byte[] png = ((TakesScreenshot) driver).getScreenshotAs(OutputType.BYTES);
                    // 同时附加到 Cucumber 报告与 Allure 报告
                    scenario.attach(png, "image/png", "失败截图-" + scenario.getName());
                    Allure.addAttachment("失败截图-" + scenario.getName(),
                            "image/png", new ByteArrayInputStream(png), ".png");
                } catch (Exception ignored) {
                    // 截图失败不影响用例结果本身
                }
            }
            driver.quit();
        }
    }
}
