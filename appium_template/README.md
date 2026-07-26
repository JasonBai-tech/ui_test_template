# Appium Template Framework (POM)

A cross-platform Appium UI automation template built with the **Page Object
Model**. It supports **Android**, **iOS** and **HarmonyOS** from a single
codebase — you switch the target platform with one config value or an
environment variable.

## Directory structure

```
appium_template/
├── config/
│   ├── config.yaml          # platform selection, appium server, capabilities
│   └── settings.py          # config loader (env override supported)
├── core/
│   ├── driver_factory.py    # builds the Appium driver per platform
│   └── base_page.py         # common element actions (click/input/wait...)
├── pages/                   # Page Objects, one package per platform
│   ├── android/login_page.py
│   ├── ios/login_page.py
│   └── harmony/login_page.py
├── tests/                   # Test cases, one package per platform
│   ├── conftest.py          # driver fixture + failure screenshots
│   ├── android/test_login.py
│   ├── ios/test_login.py
│   └── harmony/test_login.py
├── data/test_data.yaml      # test data
├── utils/                   # logger, yaml reader
├── reports/                 # html report, logs, screenshots
├── pytest.ini
└── requirements.txt
```

## Setup

```bash
# from the project root, using the existing venv
source venv/bin/activate
pip install -r requirements.txt
```

You also need the Appium 2.x server and the platform drivers installed:

```bash
npm i -g appium
appium driver install uiautomator2   # Android
appium driver install xcuitest       # iOS
# HarmonyOS driver: install per your driver vendor's instructions
appium                               # start the server (default :4723)
```

## Configure

Edit `config/config.yaml`:

- `platform`: the default target (`android` | `ios` | `harmony`).
- `appium`: server host / port / base path.
- `capabilities`: per-platform desired capabilities — set your real
  `deviceName`, `platformVersion`, `appPackage`/`bundleId`/`bundleName`, or the
  path to your `app` build.

## Run

The active platform comes from `config.yaml`, or override it at runtime with the
`PLATFORM` environment variable:

```bash
# run the platform set in config.yaml
pytest

# run a specific platform (overrides config + selects the marker)
PLATFORM=android pytest -m android
PLATFORM=ios     pytest -m ios
PLATFORM=harmony pytest -m harmony

# run a single test file
PLATFORM=ios pytest tests/ios/test_login.py
```

An HTML report is written to `reports/report.html`; logs go to
`reports/logs/run.log`, and failure screenshots to `reports/screenshots/`.

## How it fits together

1. `tests/conftest.py` exposes a `driver` fixture that calls
   `core.driver_factory.create_driver()`.
2. The factory reads the active platform + capabilities via `config.settings`
   and returns a connected `webdriver.Remote`.
3. Tests instantiate the platform's Page Object (subclass of
   `core.base_page.BasePage`) and drive the app through business methods like
   `login()` — locators live in the page object, never in the test.

## Adding a new page

1. Create `pages/<platform>/<name>_page.py` subclassing `BasePage`.
2. Declare locators as `(AppiumBy.X, "value")` class attributes.
3. Expose business methods (e.g. `search()`, `add_to_cart()`).
4. Write a test under `tests/<platform>/` that uses the `driver` fixture.

## H5 / 混合(Hybrid)App / 小程序

原生控件、H5 页面、小程序页面分处不同的「上下文(context)」：原生固定为
`NATIVE_APP`，每个 WebView 是一个 `WEBVIEW_*` 上下文。操作 H5/小程序前必须先
切换上下文，`BasePage` 已内置相关 API：

- `get_contexts()` — 列出所有上下文
- `switch_to_webview(name=None)` — 切到 WebView（不传自动选第一个）
- `switch_to_native()` — 切回原生
- `current_context()` — 查看当前上下文

示例见 [`pages/common/webview_page.py`](pages/common/webview_page.py)：

```python
page = WebViewPage(driver)
page.enter_h5()            # 切到 H5/小程序的 WebView 上下文
page.search("appium")      # 用 By.CSS_SELECTOR 等 Web 定位符操作
page.leave_h5()            # 切回原生
```

要点：
- WebView 里的定位符改用 selenium 的 `By`（CSS/XPath），不是 `AppiumBy`。
- 需要在 `config/config.yaml` 里打开对应 capabilities（Android 需配
  `chromedriver`；小程序还要设 `chromeOptions.androidProcess`；iOS 走 WebKit
  代理，一般无需 chromedriver）。相关注释已写在配置文件里。
- 小程序可能有多个 WebView，先 `get_contexts()` 打印，再用
  `switch_to_webview("具体名字")` 精确切换。

## 图像匹配定位（算法复用 Airtest）

当控件没有可用的 id/文本（Canvas 绘制、游戏、图表、图标、验证码等）时，可用
「截图找图」的方式定位。**底层的模板匹配 / 特征点匹配算法全部复用
[Airtest](https://github.com/AirtestProject/Airtest) 开源项目（Apache-2.0）**，
本框架仅在 [`core/image_match.py`](core/image_match.py) 里做封装（该文件头有明确
的来源声明），并在 `BasePage` 暴露了这些 API：

- `find_image(path, method=..., feature=...)` — 找图，返回中心点逻辑坐标或 None
- `image_exists(path)` — 图是否存在
- `wait_image(path, timeout=...)` — 轮询等待图出现
- `tap_image(path)` — 找到并点击图的中心

两种匹配方式：
- `method="template"`（默认）：模板匹配，快，要求截图与模板**同分辨率/缩放**。
- `method="feature"`：特征点匹配（`feature` 可选 sift/surf/brief/kaze/brisk/akaze/orb），
  抗缩放/旋转，适合不同分辨率机型。

```python
page = LoginPage(driver)
page.tap_image("data/images/login_btn.png")                       # 模板匹配点击
pt = page.find_image("data/images/icon.png", method="feature")    # 特征点匹配找坐标
page.wait_image("data/images/home.png", timeout=20)               # 等图出现
```

把模板小图放在 `data/images/`；示例用例见
[`tests/common/test_image_locate.py`](tests/common/test_image_locate.py)，运行：
`PLATFORM=android pytest -m image`。

> 注：高分屏截图分辨率通常大于逻辑坐标，`BasePage` 会自动把匹配到的像素坐标
> 按比例换算回 driver 逻辑坐标，`tap_image` 因此能点准。

## OCR 文字定位（算法/模型复用 RapidOCR）

当控件没有 id、但屏幕上有可见文字（如"登录""同意并继续"）时，可用 OCR 识别文字
并点击。**底层的文字检测 / 识别算法与模型全部复用
[RapidOCR](https://github.com/RapidAI/RapidOCR)（PaddleOCR 的 ONNX 移植版，
Apache-2.0）**，本框架仅在 [`core/ocr_locate.py`](core/ocr_locate.py) 里做封装
（文件头有明确来源声明），并在 `BasePage` 暴露了这些 API：

- `find_text(keyword, match=..., ignore_case=...)` — 找文字，返回中心逻辑坐标或 None
- `text_exists(keyword)` — 文字是否存在
- `wait_text(keyword, timeout=...)` — 轮询等待文字出现
- `tap_text(keyword)` — 找到并点击文字中心

```python
page = LoginPage(driver)
page.tap_text("登录")                       # OCR 找到"登录"并点击
assert page.text_exists("欢迎")             # 判断是否有"欢迎"
page.wait_text("首页", timeout=20)          # 等"首页"出现
page.find_text("Login", match="exact")      # 完全相等匹配
```

示例用例见 [`tests/common/test_ocr_locate.py`](tests/common/test_ocr_locate.py)，
运行：`PLATFORM=android pytest -m ocr`。

> 依赖提示：RapidOCR 需 `numpy<2`，并与 Airtest 共用 `opencv-contrib-python`，
> **不要再单独安装 `opencv-python`**（两个 OpenCV 发行版装在一起会破坏 `cv2`）。
> 首次调用会加载 OCR 模型，稍慢；之后引擎单例复用。



