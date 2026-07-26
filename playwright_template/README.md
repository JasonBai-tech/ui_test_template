# Playwright POM 学习项目

一个使用 **Playwright + Pytest + POM（Page Object Model 页面对象模型）** 的自动化测试学习项目。
被测站点为 [SauceDemo](https://www.saucedemo.com)（官方自动化练习站点）。

## 一、目录结构

```
playwright/
├── config/
│   └── settings.py        # 全局配置：URL、账号、超时、浏览器、窗口大小
├── pages/                 # 页面对象（POM 核心）
│   ├── base_page.py       # 基类：封装所有常用 Playwright API（附中文讲解）
│   ├── login_page.py      # 登录页
│   ├── inventory_page.py  # 商品列表页
│   └── cart_page.py       # 购物车页
├── tests/                 # 测试用例（含 Allure 注解）
│   ├── conftest.py        # pytest fixtures（浏览器/页面对象注入、失败截图）
│   ├── test_login.py      # 登录测试（含参数化）
│   ├── test_inventory.py  # 商品列表测试
│   ├── test_cart.py       # 购物车端到端测试
│   └── test_highlight_demo.py  # 自动高亮演示
├── utils/
│   └── logger.py          # 日志封装（控制台 + logs/ 文件）
├── logs/                  # 运行日志（按天分文件，自动生成）
├── reports/
│   └── allure-results/    # Allure 原始结果（运行后生成）
├── run.py                 # 统一运行入口（选浏览器/窗口/报告）
├── pytest.ini             # pytest 配置
└── requirements.txt       # 依赖清单
```

## 二、什么是 POM（Page Object Model）

核心思想：**把「页面」抽象成「类」**。

- 每个页面 = 一个类（如 `LoginPage`）。
- 页面上的元素定位符 = 类的常量（放在类顶部，UI 变了只改这一处）。
- 页面上的操作 = 类的方法（如 `login()`、`add_item_to_cart()`）。
- 测试用例只调用语义化方法，**不出现任何 CSS/XPath 选择器**。

好处：UI 改动时只需修改页面类，无需改动大量测试；测试可读性高、可复用。

本项目的分层：
```
测试用例 (tests/)  ->  页面对象 (pages/)  ->  BasePage 封装  ->  Playwright 原生 API
```

## 三、环境准备

```bash
# 1. 安装依赖
venv/bin/pip3 install -r requirements.txt

# 2. 安装浏览器引擎（正常网络环境）
#    Chrome/Edge 复用系统已装浏览器，无需下载；Firefox/Safari 需装引擎：
venv/bin/python -m playwright install chromium firefox webkit

# 3. 安装 Allure 命令行工具（用于渲染报告，基于 Java）
brew install allure
```

> ⚠️ 若网络无法下载 Playwright 内置浏览器（如本机被 403 拦截），
> 项目已默认使用系统安装的 **Google Chrome**（`config/settings.py` 中 `BROWSER_CHANNEL="chrome"`）。
> 想用 Playwright 内置 Chromium，用 `python run.py -b chromium` 即可。

## 四、运行测试

推荐用根目录的 **`run.py`** 统一入口（自动处理浏览器/窗口/报告）：

```bash
python run.py                       # 默认 Chrome，跑全部用例
python run.py -b edge               # 用 Microsoft Edge
python run.py -b firefox            # 用 Firefox
python run.py -b safari             # 用 Safari(WebKit 内核)
python run.py -b chromium           # 用 Playwright 内置 Chromium

python run.py --headless            # 无头模式（不显示窗口）
python run.py --slowmo 0            # 全速跑（每步不加延迟，适合 CI）
python run.py --no-highlight        # 关闭元素高亮红框
python run.py --window 1920x1080    # 自定义窗口大小

python run.py -k login              # 只跑名字里含 login 的用例
python run.py tests/test_cart.py    # 指定文件/目录/用例
python run.py --clean --report      # 清历史结果 + 跑完自动打开 Allure 报告
```

也可以直接用原生 pytest：

```bash
venv/bin/python -m pytest tests/                 # 默认 chromium
venv/bin/python -m pytest --browser firefox      # 指定引擎
```

### 查看 Allure 报告

```bash
# 跑完测试后（结果在 reports/allure-results）：
allure serve reports/allure-results              # 一键启动本地服务并打开
# 或生成静态报告目录：
allure generate reports/allure-results -o reports/allure-report --clean
```

> 用例失败时会**自动截图并附加到 Allure 报告**（见 `tests/conftest.py`）。
> 运行日志同时输出到控制台和 `logs/test_YYYYMMDD.log`。

## 五、Playwright 常用 API 速查

> 完整封装与逐条中文讲解见 [`pages/base_page.py`](pages/base_page.py)。

### 1. 核心对象
| 对象 | 说明 |
|------|------|
| `Browser` | 浏览器进程 |
| `BrowserContext` | 独立的浏览器上下文（相当于无痕窗口，隔离 cookie/缓存），每个测试独立 |
| `Page` | 标签页，**最常用**，几乎所有操作都从 `page` 出发 |
| `Locator` | 定位器（惰性、自动等待），推荐用它而非旧的 `element_handle` |

### 2. 导航
```python
page.goto("https://...")        # 打开网址（自动等待加载）
page.reload()                   # 刷新
page.go_back()                  # 后退
page.title()                    # 页面标题
page.url                        # 当前 URL（属性）
```

### 3. 元素定位（推荐语义化定位器，贴近用户视角）
```python
page.locator("#id .class")               # CSS / XPath 通用
page.get_by_role("button", name="Login") # 按 ARIA 角色（最推荐）
page.get_by_text("提交")                  # 按可见文本
page.get_by_placeholder("Username")      # 按 placeholder
page.get_by_test_id("login-button")      # 按 data-testid（最稳定）
```

### 4. 交互动作（全部自带「自动等待 + 可操作性检查」）
```python
locator.click()                     # 点击
locator.dblclick()                  # 双击
locator.fill("text")                # 填写输入框（先清空）
locator.press_sequentially("txt")   # 逐字符输入（模拟真人打字）
locator.press("Enter")              # 按键
locator.check() / uncheck()         # 勾选/取消复选框
locator.select_option("value")      # 下拉框选择
locator.hover()                     # 悬停
```

### 5. 读取信息
```python
locator.inner_text()        # 元素文本
locator.input_value()       # 输入框当前值
locator.get_attribute("href")
locator.count()             # 匹配元素个数
locator.is_visible()        # 是否可见
locator.all_inner_texts()   # 批量获取所有匹配元素文本
```

### 6. 等待
```python
locator.wait_for(state="visible")           # 等待元素可见
page.wait_for_url("**/inventory.html")      # 等待 URL 变化
page.wait_for_load_state("networkidle")     # 等待网络空闲
```
> Playwright 的操作和断言默认都会**自动等待+重试**（默认 30s），
> 因此绝大多数情况下**不需要手动 sleep**。

### 7. 断言（`expect()` 自带自动重试，首选）
```python
from playwright.sync_api import expect
expect(locator).to_be_visible()
expect(locator).to_have_text("Products")
expect(locator).to_contain_text("part")
expect(page).to_have_url(re.compile(r".*inventory\.html"))
expect(page).to_have_title("Swag Labs")
```

### 8. 其它
```python
page.screenshot(path="a.png", full_page=True)   # 截图
page.evaluate("() => document.title")            # 执行 JS
```

## 六、pytest-playwright 内置 fixture

安装 `pytest-playwright` 后，测试函数可直接注入以下参数（无需手动创建浏览器）：

| fixture | 作用域 | 说明 |
|---------|--------|------|
| `playwright` | session | Playwright 实例 |
| `browser` | session | 浏览器实例（全程复用） |
| `context` | function | 每个测试独立的上下文（隔离状态） |
| `page` | function | 每个测试独立的标签页（最常用） |

本项目在 [`tests/conftest.py`](tests/conftest.py) 中：
- 通过 `browser_type_launch_args` 覆盖启动参数（有头/无头、慢放、chromium 的 channel）；
- 通过 `browser_context_args` 设置窗口大小(viewport)、baseURL；
- 提供 `login_page`、`inventory_page` 两个页面对象 fixture，测试直接拿来即用；
- `pytest_runtest_makereport` hook：用例失败时自动截图并附加到 Allure 报告。

> 浏览器复用策略：整轮测试只启动**一个**浏览器进程（`browser` 是 session 级），
> 但每个用例都有独立的 `context`（无痕窗口）和 `page`，用例间状态互不污染。

## 七、配置项（config/settings.py）

所有配置都可用**环境变量**覆盖，`run.py` 也会把命令行参数转成这些环境变量：

| 配置 | 环境变量 | 默认值 | 说明 |
|------|----------|--------|------|
| 站点地址 | `BASE_URL` | `https://www.saucedemo.com` | 被测站点 |
| 操作超时 | `PW_TIMEOUT` | `10000` | 毫秒 |
| 无头模式 | `HEADLESS` | `false` | true=不显示窗口 |
| 慢放 | `SLOW_MO` | `1000` | 每步延迟毫秒，CI 建议 0 |
| 高亮红框 | `HIGHLIGHT` | `true` | 操作元素前画红框 |
| **窗口宽** | `VIEWPORT_WIDTH` | `1280` | 视口宽度（像素） |
| **窗口高** | `VIEWPORT_HEIGHT` | `800` | 视口高度（像素） |
| 浏览器引擎 | `BROWSER` | `chromium` | chromium/firefox/webkit |
| 浏览器通道 | `BROWSER_CHANNEL` | `chrome` | chrome/msedge（仅 chromium） |

### 自定义窗口大小的三种方式

```bash
# 方式一：run.py（推荐，最简单）
python run.py --window 1920x1080

# 方式二：环境变量
VIEWPORT_WIDTH=1920 VIEWPORT_HEIGHT=1080 venv/bin/python -m pytest tests/

# 方式三：改默认值 config/settings.py 里的 VIEWPORT_WIDTH / VIEWPORT_HEIGHT
```

> 说明：这里设置的是 **viewport（网页可视区域）** 大小，也是最常用的“窗口尺寸”控制方式。
> 有头模式下浏览器窗口会随之调整；无头模式下它就是渲染画布尺寸，直接影响截图大小。

## 八、扩展练习建议

1. 补充 `CheckoutPage`（结算页），完成完整下单流程的端到端测试。
2. 引入 `page.route()` 做网络拦截 / Mock 数据。
3. 用 `@allure.attach` 把关键页面文本/HTML 也附加到报告里。
4. 接入 CI（GitHub Actions），跑多浏览器矩阵并归档 Allure 报告。
