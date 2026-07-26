package com.saucedemo.support;

import com.saucedemo.config.Settings;
import org.openqa.selenium.Dimension;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.edge.EdgeOptions;
import org.openqa.selenium.edge.EdgeDriver;
import org.openqa.selenium.firefox.FirefoxOptions;
import org.openqa.selenium.firefox.FirefoxDriver;
import org.openqa.selenium.safari.SafariDriver;

/**
 * WebDriver 工厂：按 Settings.BROWSER 创建浏览器（对应 Python 版 environment.py 的 _make_driver）。
 *
 * <p>Selenium 4.6+ 自带 Selenium Manager，会自动下载匹配的 driver，无需手动安装。</p>
 */
public final class DriverFactory {

    private DriverFactory() {
    }

    public static WebDriver createDriver() {
        String name = Settings.BROWSER;
        int width = Settings.VIEWPORT_WIDTH;
        int height = Settings.VIEWPORT_HEIGHT;

        WebDriver driver;
        switch (name) {
            case "chrome": {
                ChromeOptions opts = new ChromeOptions();
                if (Settings.HEADLESS) {
                    opts.addArguments("--headless=new");
                }
                opts.addArguments("--window-size=" + width + "," + height);
                driver = new ChromeDriver(opts);
                break;
            }
            case "edge": {
                EdgeOptions opts = new EdgeOptions();
                if (Settings.HEADLESS) {
                    opts.addArguments("--headless=new");
                }
                opts.addArguments("--window-size=" + width + "," + height);
                driver = new EdgeDriver(opts);
                break;
            }
            case "firefox": {
                FirefoxOptions opts = new FirefoxOptions();
                if (Settings.HEADLESS) {
                    opts.addArguments("--headless");
                }
                driver = new FirefoxDriver(opts);
                break;
            }
            case "safari": {
                // Safari 不支持无头模式；首次使用需先执行：safaridriver --enable
                driver = new SafariDriver();
                break;
            }
            default:
                throw new IllegalArgumentException(
                        "不支持的浏览器: " + name + "（可选 chrome/edge/firefox/safari）");
        }

        driver.manage().window().setSize(new Dimension(width, height));
        return driver;
    }
}
