"""全局配置：把与环境相关的东西（URL、账号、超时、浏览器、窗口大小）集中在一处，方便切换环境。

所有配置都可用环境变量覆盖；run.py 会把命令行参数转成这些环境变量。
"""
import os


class Settings:
    # 被测站点（SauceDemo 是官方提供的自动化练习站点）
    BASE_URL: str = os.getenv("BASE_URL", "https://www.saucedemo.com")

    # 测试账号（练习站点公开账号）
    STANDARD_USER: str = "standard_user"
    LOCKED_USER: str = "locked_out_user"
    PASSWORD: str = "secret_sauce"

    # 默认显式等待超时（秒）。Selenium 的 WebDriverWait 以“秒”为单位（与 Playwright 的毫秒不同）。
    DEFAULT_TIMEOUT: int = int(os.getenv("SE_TIMEOUT", "10"))

    # 是否以无头模式运行（True=不显示浏览器窗口；False=显示窗口，便于调试）。
    # 注意：Safari 不支持无头模式，设置了也会被忽略。
    HEADLESS: bool = os.getenv("HEADLESS", "false").lower() == "true"

    # 运行速度放慢（毫秒）：在每个动作前 sleep 一小段，方便肉眼观察每一步。
    # Selenium 没有内置 slow_mo，这里由 BasePage 用 time.sleep 模拟。想全速跑（如 CI）设为 0。
    SLOW_MO: int = int(os.getenv("SLOW_MO", "500"))

    # 可视化调试：操作元素前自动给元素画红框（True=开启/False=关闭）
    HIGHLIGHT: bool = os.getenv("HIGHLIGHT", "true").lower() == "true"

    # 浏览器窗口大小（像素）。可用环境变量或 run.py 的 --window 覆盖。
    #   例：VIEWPORT_WIDTH=1920 VIEWPORT_HEIGHT=1080
    VIEWPORT_WIDTH: int = int(os.getenv("VIEWPORT_WIDTH", "1280"))
    VIEWPORT_HEIGHT: int = int(os.getenv("VIEWPORT_HEIGHT", "800"))

    # 浏览器：chrome / edge / firefox / safari。
    # 与 Playwright 不同，Selenium 用这个配置直接决定启动哪个浏览器（见 features/environment.py）。
    # Selenium 4.6+ 自带 Selenium Manager，会自动下载对应驱动，无需手动装 driver。
    BROWSER: str = os.getenv("BROWSER", "chrome").lower()


settings = Settings()
