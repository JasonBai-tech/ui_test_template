package com.saucedemo.config;

/**
 * 全局配置：把与环境相关的东西（URL、账号、超时、浏览器、窗口大小）集中在一处，方便切换环境。
 *
 * <p>对应 Python 版的 config/settings.py。所有配置都可用 <b>环境变量</b> 或 <b>-D 系统属性</b> 覆盖，
 * 系统属性优先级高于环境变量。例如：</p>
 * <pre>
 *   mvn test -DBROWSER=firefox -DHEADLESS=true
 *   BROWSER=edge mvn test
 * </pre>
 */
public final class Settings {

    private Settings() {
    }

    /** 读取配置：优先系统属性(-Dkey)，其次环境变量，最后默认值。 */
    private static String get(String key, String def) {
        String v = System.getProperty(key);
        if (v == null || v.isEmpty()) {
            v = System.getenv(key);
        }
        return (v == null || v.isEmpty()) ? def : v;
    }

    private static int getInt(String key, int def) {
        try {
            return Integer.parseInt(get(key, String.valueOf(def)));
        } catch (NumberFormatException e) {
            return def;
        }
    }

    private static boolean getBool(String key, boolean def) {
        return Boolean.parseBoolean(get(key, String.valueOf(def)));
    }

    // 被测站点（SauceDemo 是官方提供的自动化练习站点）
    public static final String BASE_URL = get("BASE_URL", "https://www.saucedemo.com");

    // 测试账号（练习站点公开账号）
    public static final String STANDARD_USER = "standard_user";
    public static final String LOCKED_USER = "locked_out_user";
    public static final String PASSWORD = "secret_sauce";

    // 默认显式等待超时（秒）。Selenium 的 WebDriverWait 以“秒”为单位。
    public static final int DEFAULT_TIMEOUT = getInt("SE_TIMEOUT", 10);

    // 是否以无头模式运行（true=不显示浏览器窗口）。注意：Safari 不支持无头模式，设置了也会被忽略。
    public static final boolean HEADLESS = getBool("HEADLESS", false);

    // 运行速度放慢（毫秒）：在每个动作前 sleep 一小段，方便肉眼观察每一步。想全速跑（如 CI）设为 0。
    public static final int SLOW_MO = getInt("SLOW_MO", 500);

    // 可视化调试：操作元素前自动给元素画红框（true=开启/false=关闭）
    public static final boolean HIGHLIGHT = getBool("HIGHLIGHT", true);

    // 浏览器窗口大小（像素）。
    public static final int VIEWPORT_WIDTH = getInt("VIEWPORT_WIDTH", 1280);
    public static final int VIEWPORT_HEIGHT = getInt("VIEWPORT_HEIGHT", 800);

    // 浏览器：chrome / edge / firefox / safari。Selenium 4.6+ 自带 Selenium Manager，自动下载驱动。
    public static final String BROWSER = get("BROWSER", "chrome").toLowerCase();
}
