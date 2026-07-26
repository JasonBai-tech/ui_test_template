# Cucumber(Behave) + Selenium POM 学习项目

一个使用 **Behave（Python 版 Cucumber）+ Selenium + POM（Page Object Model 页面对象模型）**
的 BDD 自动化测试学习项目。被测站点为 [SauceDemo](https://www.saucedemo.com)（官方自动化练习站点）。

> 本项目与同目录下的 `playwright_template` / `selenium_template` 功能完全一致，
> 区别在于：这里用 **Gherkin(.feature) + 步骤定义** 的 BDD 方式组织用例（Cucumber 风格），
> 底层浏览器自动化用 **Selenium**。

## 一、目录结构

```
cucumber_selenium_template/
├── config/
│   └── settings.py         # 全局配置：URL、账号、超时、浏览器、窗口大小
├── pages/                  # 页面对象（POM 核心，与 selenium_template 完全一致）
│   ├── base_page.py        # 基类：封装所有常用 Selenium API（附中文讲解）
│   ├── login_page.py       # 登录页
│   ├── inventory_page.py   # 商品列表页
│   └── cart_page.py        # 购物车页
├── features/               # BDD 核心：Gherkin 特性文件 + 步骤定义 + 钩子
│   ├── environment.py      # Behave 钩子（建/关浏览器、失败截图）≈ pytest 的 conftest
│   ├── login.feature       # 登录（含场景大纲/参数化）
│   ├── inventory.feature   # 商品列表
│   ├── cart.feature        # 购物车端到端
│   ├── highlight_demo.feature  # 自动高亮/包含文本定位演示
│   └── steps/              # 步骤定义（把中文步骤翻译成 Python + 页面对象调用）
│       ├── common_steps.py
│       ├── login_steps.py
│       ├── inventory_steps.py
│       └── cart_steps.py
├── utils/
│   └── logger.py           # 日志封装（控制台 + logs/ 文件）
├── logs/                   # 运行日志（按天分文件，自动生成）
├── reports/
│   └── allure-results/     # Allure 原始结果（运行后生成）
├── run.py                  # 统一运行入口（选浏览器/窗口/报告）
├── behave.ini              # Behave 配置（语言、路径、Allure 输出）
└── requirements.txt        # 依赖清单
```

## 二、什么是 BDD / Cucumber

**BDD（行为驱动开发）** 用「自然语言」描述软件行为，让业务、测试、开发能读懂同一份用例。
**Cucumber** 是最流行的 BDD 工具，用 **Gherkin** 语法写「特性文件（.feature）」：

```gherkin
功能: 登录模块
  场景: 标准账号可成功登录并进入商品列表页
    假如 打开登录页        # Given：前置条件
    当 使用标准账号登录     # When：执行动作
    那么 应进入商品列表页    # Then：验证结果
```

- **Behave** 是 Python 版 Cucumber。每一句「步骤」由 `features/steps/` 下的 Python 函数实现，
  函数里再调用页面对象（POM）完成实际操作。
- 关键字（中文）：`功能`(Feature) / `场景`(Scenario) / `场景大纲`(Scenario Outline) /
  `背景`(Background) / `假如`(Given) / `当`(When) / `那么`(Then) / `而且`(And) / `例子`(Examples)。

三层分层：
```
特性文件 (.feature)  ->  步骤定义 (steps/)  ->  页面对象 (pages/)  ->  BasePage 封装  ->  Selenium 原生 API
```

## 三、与 pytest 版（playwright/selenium_template）的对应关系

| pytest 版 | 本项目（Behave） |
|-----------|-----------------|
| `tests/test_*.py` 测试函数 | `features/*.feature` 的场景 + `steps/*.py` |
| `@pytest.mark.parametrize` | `场景大纲(Scenario Outline)` + `例子(Examples)` 表格 |
| `conftest.py` 的 fixture | `features/environment.py` 的钩子 + Given 步骤 |
| `inventory_page` fixture | `背景(Background)` 里的「已用标准账号登录…」步骤 |
| 失败自动截图 hook | `environment.py` 的 `after_scenario` |
| `pytest` 命令 | `behave` 命令 |

用例覆盖与原项目一致：登录成功 / 锁定账号 / 非法输入参数化、商品数量 / 加购角标 / 排序、
购物车查看 / 继续购物、自动高亮 / 包含文本定位。

## 四、环境准备

```bash
# 1. 建虚拟环境并安装依赖
python3 -m venv venv
venv/bin/pip3 install -r requirements.txt

# 2. 浏览器驱动：Selenium 4.6+ 自带 Selenium Manager，会自动下载匹配的 driver，无需手动装。
#    - Chrome / Edge / Firefox：装好对应浏览器即可。
#    - Safari：首次使用需执行一次（开启自动化）：
#        safaridriver --enable

# 3. 安装 Allure 命令行工具（用于渲染报告，基于 Java）
brew install allure
```

## 五、运行测试

推荐用根目录的 **`run.py`** 统一入口：

```bash
python run.py                       # 默认 Chrome，跑全部场景
python run.py -b edge               # 用 Microsoft Edge
python run.py -b firefox            # 用 Firefox
python run.py -b safari             # 用 Safari

python run.py --headless            # 无头模式（不显示窗口；Safari 不支持）
python run.py --slowmo 0            # 全速跑（每步不加延迟，适合 CI）
python run.py --no-highlight        # 关闭元素高亮红框
python run.py --window 1920x1080    # 自定义窗口大小

python run.py -k 登录                # 按场景名关键字筛选（behave --name）
python run.py -t @cart              # 按标签筛选（behave --tags）
python run.py features/cart.feature # 指定 .feature 文件/目录
python run.py --clean --report      # 清历史结果 + 跑完自动打开 Allure 报告
```

也可以直接用原生 behave（配置已写在 `behave.ini`）：

```bash
venv/bin/python -m behave                      # 跑全部
venv/bin/python -m behave features/login.feature
venv/bin/python -m behave --tags @smoke        # 按标签
BROWSER=firefox venv/bin/python -m behave      # 换浏览器（用环境变量）
```

### 查看 Allure 报告

```bash
# 跑完后（结果在 reports/allure-results）：
allure serve reports/allure-results            # 一键启动本地服务并打开
# 或生成静态报告目录：
allure generate reports/allure-results -o reports/allure-report --clean
```

> 场景失败时会**自动截图并附加到 Allure 报告**（见 `features/environment.py`）。
> 运行日志同时输出到控制台和 `logs/test_YYYYMMDD.log`。

## 六、如何新增一条用例（BDD 三步）

1. **写场景**：在对应 `.feature` 里加 `场景:`，用「假如/当/那么」描述行为。
2. **实现步骤**：若步骤是新句子，在 `features/steps/` 下写一个函数并加 `@step('...')`。
   - 步骤文本里的 `"{name}"`、`{count:d}` 会被自动解析成函数参数（parse 匹配器）。
   - 需要匹配空字符串时，用 `use_step_matcher("re")` + 正则（见 `login_steps.py`）。
3. **调页面对象**：步骤函数里通过 `context`（贯穿一个场景的上下文）拿到 `driver`/页面对象，
   调用 `pages/` 里的语义化方法完成操作与断言。

> 步骤全局共享：同一句步骤文本只需定义一次，多个 `.feature` 都能复用；
> 重复定义会报 AmbiguousStep。公共步骤放在 `common_steps.py`。

## 七、配置项（config/settings.py）

所有配置都可用**环境变量**覆盖，`run.py` 也会把命令行参数转成这些环境变量：

| 配置 | 环境变量 | 默认值 | 说明 |
|------|----------|--------|------|
| 站点地址 | `BASE_URL` | `https://www.saucedemo.com` | 被测站点 |
| 显式等待超时 | `SE_TIMEOUT` | `10` | 秒（Selenium 以秒计） |
| 无头模式 | `HEADLESS` | `false` | true=不显示窗口（Safari 不支持） |
| 慢放 | `SLOW_MO` | `500` | 每步延迟毫秒，CI 建议 0 |
| 高亮红框 | `HIGHLIGHT` | `true` | 操作元素前画红框 |
| 窗口宽 | `VIEWPORT_WIDTH` | `1280` | 像素 |
| 窗口高 | `VIEWPORT_HEIGHT` | `800` | 像素 |
| 浏览器 | `BROWSER` | `chrome` | chrome/edge/firefox/safari |

## 八、扩展练习建议

1. 补充 `CheckoutPage`（结算页）+ 一条结算 `.feature`，完成完整下单流程。
2. 用 `场景大纲` 参数化更多加购/排序组合。
3. 给场景打 `@标签` 并用 `run.py -t` 做分组冒烟/回归。
4. 接入 CI（GitHub Actions），跑多浏览器矩阵并归档 Allure 报告。
