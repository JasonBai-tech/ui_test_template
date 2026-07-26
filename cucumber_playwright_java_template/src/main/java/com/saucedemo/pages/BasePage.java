package com.saucedemo.pages;

import com.saucedemo.config.Settings;
import com.saucedemo.utils.LogUtil;
import org.openqa.selenium.By;
import org.openqa.selenium.JavascriptExecutor;
import org.openqa.selenium.Keys;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.interactions.Actions;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.Select;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.slf4j.Logger;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.stream.Collectors;

/**
 * BasePage —— 所有页面对象的父类（Selenium 版），对应 Python 版 pages/base_page.py。
 *
 * <p>POM（Page Object Model）思想：每个页面/组件是一个类；页面上的“元素定位”和“操作行为”
 * 封装成类的属性和方法，测试用例只调用这些语义化方法（如 login()、addToCart()），
 * 这样当页面 UI 改动时，只需改页面类，不用改所有测试。</p>
 *
 * <p>本文件同时充当「Selenium(Java) 常用 API 速查手册」：每个封装方法都注明了它底层调用的原生
 * Selenium API 与用途。</p>
 *
 * <pre>
 * 【等待机制】本项目统一用“显式等待”WebDriverWait + ExpectedConditions，默认超时 Settings.DEFAULT_TIMEOUT(10s)。
 *            隐式等待被关闭(设 0)，避免两者叠加导致等待不可控。
 *
 * 【selector 约定】
 *   - 默认按 CSS 选择器解析（与 Python 项目里的选择器字符串完全一致，可直接复用）。
 *   - 以 "//" 开头或 "xpath=" 前缀的按 XPath 解析。
 * </pre>
 */
public class BasePage {

    protected final WebDriver driver;
    protected final int timeout;
    private static final Logger log = LogUtil.get();

    public BasePage(WebDriver driver) {
        this.driver = driver;
        this.timeout = Settings.DEFAULT_TIMEOUT;
        // 关闭隐式等待，统一使用显式等待。
        this.driver.manage().timeouts().implicitlyWait(Duration.ZERO);
    }

    // ------------------------------------------------------------------
    // 内部工具
    // ------------------------------------------------------------------

    /** 把选择器字符串解析成 Selenium 的 By。默认 CSS，"//" 或 "xpath=" 前缀为 XPath。 */
    protected By by(String selector) {
        if (selector.startsWith("//") || selector.startsWith("(//")) {
            return By.xpath(selector);
        }
        if (selector.startsWith("xpath=")) {
            return By.xpath(selector.substring("xpath=".length()));
        }
        return By.cssSelector(selector);
    }

    protected WebDriverWait waiter() {
        return waiter(timeout);
    }

    protected WebDriverWait waiter(int seconds) {
        return new WebDriverWait(driver, Duration.ofSeconds(seconds));
    }

    /** slow_mo：动作前固定延迟，方便肉眼观察。SLOW_MO=0 时不生效。 */
    protected void pause() {
        if (Settings.SLOW_MO > 0) {
            sleep(Settings.SLOW_MO);
        }
    }

    /** 内部辅助：操作元素前自动高亮。HIGHLIGHT 关闭时什么都不做。 */
    protected void autoHighlight(WebElement element) {
        if (Settings.HIGHLIGHT) {
            highlightElement(element, 800, "red");
        }
    }

    // ------------------------------------------------------------------
    // 一、导航类 API
    // ------------------------------------------------------------------

    /** 打开网址。 API: driver.get(url)。传空则打开 BASE_URL。 */
    public void goTo(String url) {
        String target = (url == null || url.isEmpty()) ? Settings.BASE_URL : url;
        log.info("导航到: {}", target);
        driver.get(target);
    }

    /** 刷新页面。 API: driver.navigate().refresh() */
    public void reload() {
        driver.navigate().refresh();
    }

    /** 浏览器后退。 API: driver.navigate().back() */
    public void goBack() {
        driver.navigate().back();
    }

    /** 获取页面标题。 API: driver.getTitle() */
    public String getTitle() {
        return driver.getTitle();
    }

    /** 获取当前 URL。 API: driver.getCurrentUrl() */
    public String getUrl() {
        return driver.getCurrentUrl();
    }

    // ------------------------------------------------------------------
    // 二、元素定位 API
    // ------------------------------------------------------------------

    /** 定位单个元素（显式等待其出现在 DOM）。 API: WebDriverWait + presenceOfElementLocated */
    public WebElement find(String selector) {
        return waiter().until(ExpectedConditions.presenceOfElementLocated(by(selector)));
    }

    /** 定位一批元素。 API: driver.findElements()（找不到返回空列表，不报错） */
    public List<WebElement> findAll(String selector) {
        return driver.findElements(by(selector));
    }

    /** 先定位一批元素，再用“包含文本”过滤（相当于 Playwright 的 :has-text / filter）。 */
    public List<WebElement> findAllHasText(String selector, String text) {
        List<WebElement> matched = new ArrayList<>();
        for (WebElement e : findAll(selector)) {
            if (e.getText().contains(text)) {
                matched.add(e);
            }
        }
        return matched;
    }

    // ------------------------------------------------------------------
    // 三、交互动作 API —— 每个动作前自动 slow_mo + 高亮（受 Settings 控制）
    // ------------------------------------------------------------------

    /** 点击。 API: WebDriverWait + elementToBeClickable + element.click() */
    public void click(String selector) {
        log.info("点击: {}", selector);
        pause();
        WebElement el = waiter().until(ExpectedConditions.elementToBeClickable(by(selector)));
        autoHighlight(el);
        el.click();
    }

    /** 双击。 API: Actions(driver).doubleClick(element) */
    public void doubleClick(String selector) {
        pause();
        WebElement el = find(selector);
        autoHighlight(el);
        new Actions(driver).doubleClick(el).perform();
    }

    /** 填写输入框（会先清空）。 API: element.clear() + element.sendKeys(value) */
    public void fill(String selector, String value) {
        log.info("填写 {} = {}", selector, value);
        pause();
        WebElement el = find(selector);
        autoHighlight(el);
        el.clear();
        el.sendKeys(value);
    }

    /** 逐字符输入（模拟真人打字）。 */
    public void typeText(String selector, String value, long delayMs) {
        pause();
        WebElement el = find(selector);
        autoHighlight(el);
        for (char ch : value.toCharArray()) {
            el.sendKeys(String.valueOf(ch));
            sleep(delayMs);
        }
    }

    /** 按键。 API: element.sendKeys(Keys.XXX)。key 例如: Enter / Tab / Escape。 */
    public void press(String selector, String key) {
        pause();
        WebElement el = find(selector);
        autoHighlight(el);
        try {
            Keys special = Keys.valueOf(key.toUpperCase().replace(" ", "_"));
            el.sendKeys(special);
        } catch (IllegalArgumentException notSpecialKey) {
            el.sendKeys(key);
        }
    }

    /** 勾选复选框/单选框（幂等：已勾选则不动）。 */
    public void check(String selector) {
        pause();
        WebElement el = find(selector);
        autoHighlight(el);
        if (!el.isSelected()) {
            el.click();
        }
    }

    /** 取消勾选（幂等）。 */
    public void uncheck(String selector) {
        pause();
        WebElement el = find(selector);
        autoHighlight(el);
        if (el.isSelected()) {
            el.click();
        }
    }

    /** 下拉框按 value 选择。 API: new Select(element).selectByValue(value) */
    public void selectOption(String selector, String value) {
        pause();
        WebElement el = find(selector);
        autoHighlight(el);
        new Select(el).selectByValue(value);
    }

    /** 悬停。 API: Actions(driver).moveToElement(element) */
    public void hover(String selector) {
        pause();
        WebElement el = find(selector);
        autoHighlight(el);
        new Actions(driver).moveToElement(el).perform();
    }

    // ------------------------------------------------------------------
    // 四、读取信息 API
    // ------------------------------------------------------------------

    /** 获取元素文本。 API: element.getText() */
    public String textOf(String selector) {
        return find(selector).getText();
    }

    /** 获取输入框当前值。 API: element.getAttribute("value") */
    public String valueOf(String selector) {
        return find(selector).getAttribute("value");
    }

    /** 获取元素属性。 API: element.getAttribute(name) */
    public String attributeOf(String selector, String name) {
        return find(selector).getAttribute(name);
    }

    /** 匹配到的元素个数。 API: driver.findElements().size() */
    public int count(String selector) {
        return findAll(selector).size();
    }

    /** 匹配且包含指定文本的元素个数。 */
    public int countHasText(String selector, String text) {
        return findAllHasText(selector, text).size();
    }

    /** 是否可见。 API: element.isDisplayed()（元素不存在时返回 false，不报错） */
    public boolean isVisible(String selector) {
        List<WebElement> els = driver.findElements(by(selector));
        return !els.isEmpty() && els.get(0).isDisplayed();
    }

    /** 批量获取所有匹配元素文本。 */
    public List<String> allTexts(String selector) {
        return findAll(selector).stream().map(WebElement::getText).collect(Collectors.toList());
    }

    // ------------------------------------------------------------------
    // 五、显式等待 API —— 所有方法都可传 timeout(秒) 覆盖默认超时
    // ------------------------------------------------------------------

    /** 等待元素出现且可见。 API: visibilityOfElementLocated */
    public void waitForVisible(String selector) {
        waiter().until(ExpectedConditions.visibilityOfElementLocated(by(selector)));
    }

    /** 等待元素消失/隐藏。 API: invisibilityOfElementLocated */
    public void waitForHidden(String selector) {
        waiter().until(ExpectedConditions.invisibilityOfElementLocated(by(selector)));
    }

    /** 等待元素挂载到 DOM。 API: presenceOfElementLocated */
    public void waitForPresent(String selector) {
        waiter().until(ExpectedConditions.presenceOfElementLocated(by(selector)));
    }

    /** 等待 URL 包含某片段。 API: urlContains */
    public void waitForUrl(String urlPart) {
        waiter().until(ExpectedConditions.urlContains(urlPart));
    }

    /** 等待元素可点击。 API: elementToBeClickable */
    public void waitForClickable(String selector) {
        waiter().until(ExpectedConditions.elementToBeClickable(by(selector)));
    }

    /** 固定等待（硬 sleep）。不推荐在正式用例里使用，仅调试观察用。 */
    public void sleep(long milliseconds) {
        try {
            Thread.sleep(milliseconds);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    // ------------------------------------------------------------------
    // 六、断言 API —— 用 WebDriverWait 实现“带重试的断言”
    // ------------------------------------------------------------------

    /** 断言元素可见（超时未见则抛 TimeoutException）。 */
    public void expectVisible(String selector) {
        waiter().until(ExpectedConditions.visibilityOfElementLocated(by(selector)));
    }

    /** 断言元素包含文本。 API: textToBePresentInElementLocated */
    public void expectText(String selector, String text) {
        waiter().until(ExpectedConditions.textToBePresentInElementLocated(by(selector), text));
    }

    /** 断言 URL 包含某片段。 API: urlContains */
    public void expectUrl(String urlPart) {
        waiter().until(ExpectedConditions.urlContains(urlPart));
    }

    // ------------------------------------------------------------------
    // 七、其它常用 API
    // ------------------------------------------------------------------

    /** 执行 JS。 API: ((JavascriptExecutor) driver).executeScript(script, args) */
    public Object runJs(String script, Object... args) {
        return ((JavascriptExecutor) driver).executeScript(script, args);
    }

    // ------------------------------------------------------------------
    // 八、iframe —— Selenium 需要显式 switch
    // ------------------------------------------------------------------

    /** 切入 iframe。 API: driver.switchTo().frame(element) */
    public void switchToFrame(String selector) {
        driver.switchTo().frame(find(selector));
    }

    /** 切回主文档。 API: driver.switchTo().defaultContent() */
    public void switchToDefault() {
        driver.switchTo().defaultContent();
    }

    // ------------------------------------------------------------------
    // 九、多标签页 / 窗口
    // ------------------------------------------------------------------

    /** 按索引切换标签页。 API: driver.switchTo().window(handles[index]) */
    public WebDriver switchToTab(int index) {
        List<String> handles = new ArrayList<>(driver.getWindowHandles());
        driver.switchTo().window(handles.get(index));
        return driver;
    }

    // ------------------------------------------------------------------
    // 十、可视化调试：给元素画红框，肉眼看清“定位/操作到了哪里”
    // ------------------------------------------------------------------

    /** 按选择器高亮元素（注入 JS 加临时 outline）。 */
    public void highlight(String selector, int durationMs, String color) {
        highlightElement(find(selector), durationMs, color);
    }

    /** 给已定位到的元素加彩色外框并短暂高亮。 API: executeScript */
    protected void highlightElement(WebElement element, int durationMs, String color) {
        String js = ""
                + "var el = arguments[0], ms = arguments[1], color = arguments[2];"
                + "if (!el) return;"
                + "var old = el.style.outline, oldOffset = el.style.outlineOffset;"
                + "el.style.outline = '3px solid ' + color;"
                + "el.style.outlineOffset = '2px';"
                + "el.scrollIntoView({block: 'center'});"
                + "setTimeout(function () {"
                + "  el.style.outline = old;"
                + "  el.style.outlineOffset = oldOffset;"
                + "}, ms);";
        try {
            ((JavascriptExecutor) driver).executeScript(js, element, durationMs, color);
        } catch (Exception ignored) {
            // 高亮仅用于调试，失败不影响用例
        }
    }

    /** 先高亮红框、再点击。演示/调试时能清楚看到点了哪里。 */
    public void clickWithHighlight(String selector, int durationMs) {
        WebElement el = find(selector);
        highlightElement(el, durationMs, "red");
        sleep(durationMs);
        log.info("点击(高亮): {}", selector);
        el.click();
    }
}
