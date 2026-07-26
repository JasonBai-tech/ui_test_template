# Appium 环境搭建与元素定位实录

> 记录日期：2026-07-21
> 环境：macOS · PyCharm 2026.1 · Python 3.11.15 (venv) · Android 模拟器 emulator-5554
> 被测应用：今日头条 `com.ss.android.article.news`

本文档记录了从「获取应用信息」到「跑通 Appium 会话」，再到「配置 weditor 元素查看器」的完整过程，含遇到的坑与解决方案。

---

## 一、用 adb 获取应用信息（拼 capabilities）

### 1. 确认设备连接

```bash
adb devices
# emulator-5554   device
```

### 2. 获取当前前台应用的包名和 Activity（关键命令）

```bash
adb shell dumpsys window | grep -E 'mCurrentFocus|mFocusedApp'
# mCurrentFocus=Window{... com.ss.android.article.news/....activity.MainActivity}
```

### 3. 获取系统版本

```bash
adb shell getprop ro.build.version.release   # 17
adb shell getprop ro.build.version.sdk       # 37
```

### 结果汇总

| 项目 | 值 |
|------|-----|
| appPackage | `com.ss.android.article.news` |
| appActivity | `com.ss.android.article.news.activity.MainActivity` |
| deviceName | `emulator-5554` |
| platformVersion | `17` |

---

## 二、写入项目配置

修改 [config/config.yaml](../config/config.yaml) 的 `capabilities.android` 段：

```yaml
capabilities:
  android:
    platformName: Android
    appium:automationName: UiAutomator2
    appium:deviceName: emulator-5554
    appium:platformVersion: "17"
    appium:appPackage: com.ss.android.article.news
    appium:appActivity: com.ss.android.article.news.activity.MainActivity
    appium:noReset: true
    appium:newCommandTimeout: 120
```

> `core/driver_factory.py` 会自动从 config.yaml 读取 capabilities，无需改代码。

---

## 三、安装 Appium Server

Python 客户端（`Appium-Python-Client`、`selenium`）已在 venv 里，但 Node 端的 Appium Server 没装。

```bash
# 全局安装 appium
npm i -g appium                        # 装到 appium@3.5.2

# 安装 Android 驱动
appium driver install uiautomator2     # uiautomator2@8.1.0
```

启动 server：

```bash
export ANDROID_HOME=/Users/laobai/Library/Android/sdk
export ANDROID_SDK_ROOT=$ANDROID_HOME
appium server -p 4723 --base-path /
```

---

## 四、踩坑记录（3 个关键问题）

### 坑 1：URL 双斜杠导致 404

**现象**：会话创建报 `The requested resource could not be found`，server 日志显示 `POST //session`（双斜杠）。

**原因**：`config.yaml` 里 `base_path: /`，与客户端自动追加的 `/session` 拼成了 `//session`。

**解决**：`base_path` 改为空字符串。

```yaml
appium:
  host: 127.0.0.1
  port: 4723
  base_path: ""      # 末尾不要带斜杠
```

### 坑 2：ANDROID_HOME 未设置

**现象**：`Neither ANDROID_HOME nor ANDROID_SDK_ROOT environment variable was exported`。

**原因**：启动 Appium server 的进程没有 SDK 环境变量。

**解决**：启动 server 前 `export ANDROID_HOME=/Users/laobai/Library/Android/sdk`。建议永久写入 `~/.zshrc`：

```bash
export ANDROID_HOME=/Users/laobai/Library/Android/sdk
export PATH=$ANDROID_HOME/platform-tools:$PATH
```

### 坑 3：AccessibilityServiceAlreadyRegistered

**现象**：`python -m uiautomator2 init` / weditor 连接时报 `UiAutomationService ... already registered`。

**原因**：openatx uiautomator2 和 Appium 的 uiautomator2 driver **都要占用 Android 的 UiAutomation 服务，同一时刻只能一个用**，设备上残留了 Appium 的服务。

**解决**：清理设备上残留的自动化进程。

```bash
adb shell am force-stop io.appium.uiautomator2.server
adb shell am force-stop io.appium.uiautomator2.server.test
adb shell pkill -f app_process
```

---

## 五、验证会话成功

用项目的 `create_driver()` 拉起会话，成功连上今日头条：

```
Session created: 22c7f913-fefb-474c-8406-e23ffdcef617
current_package:  com.ss.android.article.news
current_activity: com.ss.android.detail.feature.detail2.view.NewDetailActivity
OK: session closed
```

---

## 六、元素定位速查

### 底层 API

```python
from appium.webdriver.common.appiumby import AppiumBy

el  = driver.find_element(AppiumBy.ID, "com.ss.android.article.news:id/xxx")
els = driver.find_elements(AppiumBy.ID, "com.ss.android.article.news:id/xxx")
```

### UiAutomator2（Android）定位策略（稳定性从高到低）

| 定位方式 | AppiumBy | 例子 |
|---------|----------|------|
| resource-id | `AppiumBy.ID` | `"com.ss.android.article.news:id/tab_home"` |
| 无障碍 desc | `AppiumBy.ACCESSIBILITY_ID` | `"首页"` |
| UiSelector | `AppiumBy.ANDROID_UIAUTOMATOR` | `'new UiSelector().text("登录")'` |
| 类名 | `AppiumBy.CLASS_NAME` | `"android.widget.Button"` |
| XPath（最慢，兜底） | `AppiumBy.XPATH` | `'//android.widget.TextView[@text="登录"]'` |

### ANDROID_UIAUTOMATOR 常见写法

```python
'new UiSelector().text("登录")'                    # 精确文本
'new UiSelector().textContains("登录")'            # 包含文本
'new UiSelector().resourceId("...:id/btn")'        # 按 id
'new UiSelector().description("首页")'             # 按 content-desc
# 可滚动查找：
'new UiScrollable(new UiSelector().scrollable(true))'
'.scrollIntoView(new UiSelector().text("退出登录"))'
```

### 项目封装用法（带自动等待，推荐）

```python
from appium.webdriver.common.appiumby import AppiumBy
from core.base_page import BasePage

class HomePage(BasePage):
    SEARCH = (AppiumBy.ID, "com.ss.android.article.news:id/search")

    def demo(self):
        self.find(self.SEARCH)           # 等出现
        self.find_clickable(self.SEARCH) # 等可点击
        self.find_all(self.SEARCH)       # 返回列表（无则 []）
        self.click(self.SEARCH)          # 封装点击
```

---

## 七、元素查看工具

### 方案 A：Appium Inspector（与项目 AppiumBy 写法一致，推荐）

- 在线版：https://inspector.appiumpro.com
- 桌面版：https://github.com/appium/appium-inspector/releases

连接配置：Host `127.0.0.1`、Port `4723`、Path `/`，Capabilities 用第二节的 JSON。

### 方案 B：weditor（openatx，本次已配置）

```bash
# 依赖修复：新版 setuptools 移除了 pkg_resources，需降级
pip install "setuptools<81"

# 启动（默认端口 17310）
python -m weditor --port 17310
```

浏览器打开 http://localhost:17310 → 填 Serial `emulator-5554` → 选 Android → Connect → 点击控件即可看属性。

> ⚠️ weditor 生成的是 openatx 语法（如 `d(resourceId="...")`），与 Appium 的 `AppiumBy` **不通用**。建议只用它查看控件的 resourceId/text 等属性值，再翻译成项目里的定位符。
>
> ⚠️ weditor 与 Appium 会话不能同时占用设备（见坑 3）。

---

## 附：常用服务端口

| 服务 | 端口 | 启动命令 |
|------|------|---------|
| Appium Server | 4723 | `appium server -p 4723 --base-path /` |
| weditor | 17310 | `python -m weditor --port 17310` |
