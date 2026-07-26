# Selenium POM 学习项目

一个使用 **Selenium + Pytest + POM（Page Object Model 页面对象模型）** 的自动化测试学习项目。
被测站点为 [SauceDemo](https://www.saucedemo.com)（官方自动化练习站点）。

> 本项目是 `playwright` 版项目的 **Selenium 复刻**，目录结构、页面对象、用例、
> 多浏览器支持、run.py、日志、Allure 报告、失败截图、元素高亮等功能一一对应，
> 便于对比两套框架的差异。

## 一、目录结构

```
selenium_template/
├── config/
│   └── settings.py        # 全局配置：URL、账号、超时、浏览器、窗口大小
├── pages/                 # 页面对象（POM 核心）
│   ├── base_page.py       # 基类：封装所有常用 Selenium API（附中文讲解）
│   ├── login_page.py      # 登录页
│   ├── inventory_page.py  # 商品列表页
│   └── cart_page.py       # 购物车页
├── tests/                 # 测试用例（含 Allure 注解）
│   ├── conftest.py        # pytest fixtures（driver 工厂、页面对象注入、失败截图）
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

分层：`测试用例 (tests/) -> 页面对象 (pages/) -> BasePage 封装 -> Selenium 原生 API`

## 三、环境准备

```bash
# 1. 创建虚拟环境并安装依赖
python3 -m venv venv
venv/bin/pip install -r requirements.txt

# 2. 浏览器驱动：Selenium 4.6+ 自带 Selenium Manager，会自动下载 chromedriver 等，无需手动装。
#    需本机已安装对应浏览器：Chrome / Edge / Firefox / Safari。

# 3. 用 Safari 需先启用一次（仅第一次）：
safaridriver --enable

# 4. 安装 Allure 命令行工具（用于渲染报告，基于 Java）
brew install allure
```

## 四、运行测试

推荐用根目录的 **`run.py`** 统一入口：

```bash
python run.py                       # 默认 Chrome，跑全部用例
python run.py -b edge               # 用 Microsoft Edge
python run.py -b firefox            # 用 Firefox
python run.py -b safari             # 用 Safari

python run.py --headless            # 无头模式（Safari 不支持，会被忽略）
python run.py --slowmo 0            # 全速跑（每步不加延迟，适合 CI）
python run.py --no-highlight        # 关闭元素高亮红框
python run.py --window 1920x1080    # 自定义窗口大小

python run.py -k login              # 只跑名字里含 login 的用例
python run.py tests/test_cart.py    # 指定文件/目录/用例
python run.py --clean --report      # 清历史结果 + 跑完自动打开 Allure 报告
```

也可以直接用原生 pytest（浏览器用环境变量指定）：

```bash
venv/bin/python -m pytest tests/                    # 默认 chrome
BROWSER=firefox venv/bin/python -m pytest tests/    # 指定 firefox
BROWSER=safari venv/bin/python -m pytest tests/test_login.py::TestLogin::test_login_success
```

### 查看 Allure 报告

```bash
allure serve reports/allure-results                 # 一键启动本地服务并打开
allure generate reports/allure-results -o reports/allure-report --clean  # 生成静态报告
```

> 用例失败时会**自动截图并附加到 Allure 报告**（见 `tests/conftest.py`）。
> 运行日志同时输出到控制台和 `logs/test_YYYYMMDD.log`。

## 五、Selenium 常用 API 速查

> 完整封装与逐条中文讲解见 [`pages/base_page.py`](pages/base_page.py)。

### 1. 核心对象
| 对象 | 说明 |
|------|------|
| `WebDriver` | 浏览器会话，几乎所有操作从 `driver` 出发 |
| `WebElement` | 已找到的页面元素（页面刷新后会失效 = stale） |
| `By` | 定位方式：`By.CSS_SELECTOR` / `By.XPATH` / `By.ID` ... |
| `WebDriverWait` + `expected_conditions` | 显式等待（推荐） |

### 2. 导航
```python
driver.get("https://...")     # 打开网址
driver.refresh()              # 刷新
driver.back()                 # 后退
driver.title                  # 页面标题（属性）
driver.current_url            # 当前 URL（属性）
```

### 3. 元素定位
```python
driver.find_element(By.CSS_SELECTOR, "#id")        # 单个（找不到抛异常）
driver.find_elements(By.CSS_SELECTOR, ".item")     # 多个（找不到返回 []）
WebDriverWait(driver, 10).until(
    EC.presence_of_element_located((By.CSS_SELECTOR, "#id")))  # 显式等待
```

### 4. 交互动作
```python
element.click()                 # 点击
element.clear(); element.send_keys("text")   # 填写
element.send_keys(Keys.ENTER)   # 按键
Select(element).select_by_value("za")         # 下拉框
ActionChains(driver).move_to_element(el).perform()   # 悬停
ActionChains(driver).double_click(el).perform()      # 双击
```

### 5. 读取信息
```python
element.text                     # 元素文本
element.get_attribute("value")   # 属性/输入框值
element.is_displayed()           # 是否可见
element.is_selected()            # 复选框是否勾选
len(driver.find_elements(...))   # 元素个数
```

### 6. 等待（显式等待，推荐）
```python
from selenium.webdriver.support import expected_conditions as EC
EC.visibility_of_element_located((By.CSS_SELECTOR, sel))   # 可见
EC.element_to_be_clickable((By.CSS_SELECTOR, sel))         # 可点击
EC.invisibility_of_element_located((By.CSS_SELECTOR, sel)) # 消失
EC.url_contains("inventory.html")                          # URL 变化
EC.text_to_be_present_in_element((By.CSS_SELECTOR, sel), "文本")
```

### 7. 其它
```python
driver.save_screenshot("a.png")          # 截图
driver.execute_script("return document.title")   # 执行 JS
driver.switch_to.frame(el) / default_content()   # iframe
driver.switch_to.window(handle)                  # 多标签页
```

## 六、Selenium vs Playwright 关键差异

| 维度 | Playwright | Selenium（本项目） |
|------|-----------|-------------------|
| 浏览器 fixture | pytest-playwright 内置 `page` | 自己写 `driver` 工厂 |
| 浏览器复用 | 进程复用 + 每用例独立 context | 每用例独立 driver（function 级） |
| 定位器 | `Locator` 惰性、自动等待 | `WebElement` 即时、可能 stale |
| 自动等待 | 操作/断言默认自动重试 | 需显式 `WebDriverWait` |
| 超时单位 | 毫秒 | 秒 |
| 选浏览器 | `pytest --browser` | 环境变量 `BROWSER` |
| slow_mo | 内置 | 用 `time.sleep` 模拟 |
| 驱动管理 | 内置浏览器 | Selenium Manager 自动下载 |

## 七、配置项（config/settings.py）

所有配置都可用**环境变量**覆盖，`run.py` 也会把命令行参数转成这些环境变量：

| 配置 | 环境变量 | 默认值 | 说明 |
|------|----------|--------|------|
| 站点地址 | `BASE_URL` | `https://www.saucedemo.com` | 被测站点 |
| 等待超时 | `SE_TIMEOUT` | `10` | 显式等待秒数 |
| 无头模式 | `HEADLESS` | `false` | true=不显示窗口（Safari 无效） |
| 慢放 | `SLOW_MO` | `500` | 每步延迟毫秒，CI 建议 0 |
| 高亮红框 | `HIGHLIGHT` | `true` | 操作元素前画红框 |
| 窗口宽 | `VIEWPORT_WIDTH` | `1280` | 窗口宽度（像素） |
| 窗口高 | `VIEWPORT_HEIGHT` | `800` | 窗口高度（像素） |
| 浏览器 | `BROWSER` | `chrome` | chrome/edge/firefox/safari |

## 八、扩展练习建议

1. 补充 `CheckoutPage`（结算页），完成完整下单流程的端到端测试。
2. 把 `driver` 改成 session 级复用 + 用例间 `driver.delete_all_cookies()` 提速。
3. 用 `@allure.attach` 把关键页面文本/HTML 也附加到报告里。
4. 接入 CI（GitHub Actions），跑多浏览器矩阵并归档 Allure 报告。
