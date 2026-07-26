"""全局配置：把与环境相关的东西（URL、账号、超时）集中在一处，方便切换环境。"""
import os


class Settings:
    # 被测站点（SauceDemo 是官方提供的自动化练习站点）
    BASE_URL: str = os.getenv("BASE_URL", "https://www.saucedemo.com")

    # 测试账号（练习站点公开账号）
    STANDARD_USER: str = "standard_user"
    LOCKED_USER: str = "locked_out_user"
    PASSWORD: str = "secret_sauce"

    # 默认等待超时（毫秒）。Playwright 的操作/断言都基于这个超时自动重试
    DEFAULT_TIMEOUT: int = int(os.getenv("PW_TIMEOUT", "10000"))

    # 是否以无头模式运行（True=不显示浏览器窗口；False=显示窗口，便于调试）
    # 默认 false = 显示浏览器窗口
    HEADLESS: bool = os.getenv("HEADLESS", "false").lower() == "true"

    # 运行速度放慢（毫秒）：在每个动作前自动加延迟，方便肉眼观察每一步。
    # 默认 1000 = 每步慢 1 秒；想全速跑（如 CI）设为 0 即可。
    SLOW_MO: int = int(os.getenv("SLOW_MO", "1000"))

    # 可视化调试：操作元素前自动给元素画红框（True=开启/False=关闭）
    HIGHLIGHT: bool = os.getenv("HIGHLIGHT", "true").lower() == "true"

    # 浏览器窗口/视口大小（像素）。可用环境变量或 run.py 的 --window 覆盖。
    #   例：VIEWPORT_WIDTH=1920 VIEWPORT_HEIGHT=1080
    VIEWPORT_WIDTH: int = int(os.getenv("VIEWPORT_WIDTH", "1280"))
    VIEWPORT_HEIGHT: int = int(os.getenv("VIEWPORT_HEIGHT", "800"))

    # 浏览器引擎（chromium / firefox / webkit）由 pytest 的 --browser 参数决定，
    # 一般通过 run.py 传入；不指定时 pytest-playwright 默认使用 chromium。

    # 浏览器通道：仅对 chromium 引擎有效。
    #   ""        -> 用 Playwright 自带的 Chromium
    #   "chrome"  -> 复用系统安装的 Google Chrome
    #   "msedge"  -> 复用系统安装的 Microsoft Edge
    # firefox / webkit 引擎不支持 channel，会被 conftest 自动忽略。
    BROWSER_CHANNEL: str = os.getenv("BROWSER_CHANNEL", "chrome")


settings = Settings()
