package com.saucedemo.support;

import com.saucedemo.pages.CartPage;
import com.saucedemo.pages.InventoryPage;
import com.saucedemo.pages.LoginPage;
import org.openqa.selenium.WebDriver;

/**
 * 测试上下文 —— 贯穿单个场景的“共享状态”，等价于 Behave 里的 context 对象。
 *
 * <p>Cucumber-JVM 的每个 .feature 场景可能由多个 steps 类共同实现（登录/库存/购物车步骤分散在不同类），
 * 它们需要共享同一个 WebDriver 和页面对象。做法是借助 <b>PicoContainer 依赖注入</b>：</p>
 * <ul>
 *   <li>Cucumber 为每个场景创建一个全新的 PicoContainer；</li>
 *   <li>各 steps 类的构造器都声明需要 TestContext，PicoContainer 会注入 <b>同一个</b> 实例；</li>
 *   <li>Hooks 也注入这同一个 TestContext，在 @Before 里创建 driver、写入 loginPage 等。</li>
 * </ul>
 *
 * <p>因此 TestContext 就是把 Behave 里 <code>context.driver</code> /
 * <code>context.login_page</code> 这些字段搬到了一个 Java 类上。</p>
 */
public class TestContext {

    public WebDriver driver;

    // 页面对象在步骤里按需创建，步骤之间通过这些字段传递（对应 Behave 的 context.xxx_page）。
    public LoginPage loginPage;
    public InventoryPage inventoryPage;
    public CartPage cartPage;
}
