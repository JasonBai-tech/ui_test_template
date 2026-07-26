package com.saucedemo.pages;

import com.saucedemo.config.Settings;
import org.openqa.selenium.WebDriver;

/**
 * 登录页面对象（Selenium 版）。对应 https://www.saucedemo.com/ 首页，即 Python 版 pages/login_page.py。
 */
public class LoginPage extends BasePage {

    // ---- 元素定位符集中放在类顶部，UI 变化只改这里（与 Python 项目完全一致的 CSS）----
    private static final String USERNAME_INPUT = "#user-name";
    private static final String PASSWORD_INPUT = "#password";
    private static final String LOGIN_BUTTON = "#login-button";
    private static final String ERROR_MESSAGE = "[data-test='error']";

    public LoginPage(WebDriver driver) {
        super(driver);
    }

    // ---- 页面行为，测试用例只调用这些语义化方法 ----

    /** 打开登录页。 */
    public LoginPage open() {
        goTo(Settings.BASE_URL);
        return this;
    }

    /** 执行登录，成功后返回下一个页面对象(InventoryPage)。 */
    public InventoryPage login(String username, String password) {
        fill(USERNAME_INPUT, username);
        fill(PASSWORD_INPUT, password);
        click(LOGIN_BUTTON);
        return new InventoryPage(driver);
    }

    /** 用标准账号登录（最常用，封装成快捷方法）。 */
    public InventoryPage loginAsStandardUser() {
        return login(Settings.STANDARD_USER, Settings.PASSWORD);
    }

    /** 预期登录失败时使用，停留在当前页以便断言错误信息。 */
    public LoginPage loginExpectingFailure(String username, String password) {
        fill(USERNAME_INPUT, username);
        fill(PASSWORD_INPUT, password);
        click(LOGIN_BUTTON);
        return this;
    }

    /** 读取登录错误提示文本。 */
    public String getErrorMessage() {
        return textOf(ERROR_MESSAGE);
    }

    public boolean isErrorVisible() {
        return isVisible(ERROR_MESSAGE);
    }
}
