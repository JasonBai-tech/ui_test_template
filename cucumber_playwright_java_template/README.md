# Cucumber-JVM + Selenium POM 学习项目（Java 版）

一个使用 **Cucumber-JVM（Java 版 Cucumber）+ Selenium + POM（Page Object Model 页面对象模型）**
的 BDD 自动化测试学习项目。被测站点为 [SauceDemo](https://www.saucedemo.com)（官方自动化练习站点）。

> 本项目是同目录下 `cucumber_selenium_template`（Python/Behave 版）的 **Java 等价实现**，
> 功能、用例、中文 Gherkin 完全一致，只是把技术栈换成 Java 生态：
>
> | Python 版 | 本项目（Java 版） |
> |-----------|------------------|
> | Behave | Cucumber-JVM（io.cucumber） |
> | selenium (py) | selenium-java |
> | pytest / behave 命令 | JUnit 5 Platform + maven-surefire |
> | allure-behave | allure-cucumber7-jvm |
> | `context` 传参 | PicoContainer 依赖注入（共享 `TestContext`） |
> | `features/environment.py` 钩子 | `Hooks.java`（`@Before`/`@After`） |
> | `run.py` | `run.sh` |
> | `behave.ini` | `junit-platform.properties` + `RunCucumberTest` |

## 一、目录结构

```
cucumber_selenium_template_java/
├── pom.xml                      # Maven 依赖与构建配置（相当于 requirements.txt + 运行器）
├── run.sh                       # 统一运行入口（选浏览器/窗口/报告），对应 Python 的 run.py
├── src/
│   ├── main/java/com/saucedemo/
│   │   ├── config/Settings.java     # 全局配置：URL、账号、超时、浏览器、窗口大小
│   │   ├── pages/                   # 页面对象（POM 核心）
│   │   │   ├── BasePage.java        # 基类：封装所有常用 Selenium API（附中文讲解）
│   │   │   ├── LoginPage.java       # 登录页
│   │   │   ├── InventoryPage.java   # 商品列表页
│   │   │   └── CartPage.java        # 购物车页
│   │   └── utils/LogUtil.java       # 日志封装（SLF4J，控制台 + logs/ 文件）
│   ├── main/resources/logback.xml   # 日志输出配置（按天分文件）
│   └── test/
│       ├── java/com/saucedemo/
│       │   ├── RunCucumberTest.java  # JUnit5 套件入口（扫描 features + glue）
│       │   ├── support/
│       │   │   ├── TestContext.java  # 贯穿场景的共享状态（≈ Behave 的 context）
│       │   │   ├── DriverFactory.java# 按浏览器创建 WebDriver
│       │   │   └── Hooks.java        # 建/关浏览器、失败截图（≈ environment.py）
│       │   └── steps/                # 步骤定义（中文步骤 -> Java + 页面对象调用）
│       │       ├── CommonSteps.java
│       │       ├── LoginSteps.java
│       │       ├── InventorySteps.java
│       │       └── CartSteps.java
│       └── resources/
│           ├── features/             # BDD 核心：Gherkin 特性文件（中文）
│           │   ├── login.feature     # 登录（含场景大纲/参数化）
│           │   ├── inventory.feature # 商品列表
│           │   ├── cart.feature      # 购物车端到端
│           │   └── highlight_demo.feature # 自动高亮/包含文本定位演示
│           ├── junit-platform.properties # Cucumber 配置（≈ behave.ini）
│           └── allure.properties     # Allure 结果目录
├── reports/allure-results/      # Allure 原始结果（运行后生成）
└── logs/                        # 运行日志（按天分文件，自动生成）
```

## 二、三层分层（与 Python 版一致）

```
特性文件 (.feature)  ->  步骤定义 (steps/)  ->  页面对象 (pages/)  ->  BasePage 封装  ->  Selenium 原生 API
```

中文 Gherkin 关键字（由每个 `.feature` 顶部的 `# language: zh-CN` 启用）：
`功能`(Feature) / `场景`(Scenario) / `场景大纲`(Scenario Outline) / `背景`(Background) /
`假如`(Given) / `当`(When) / `那么`(Then) / `而且`(And) / `例子`(Examples)。

> **步骤参数**：Behave 的 `"{item}"` / `{count:d}` 在 Cucumber 里写成 `{string}` / `{int}`
> （Cucumber Expressions）。`{string}` 天然支持匹配空字符串 `""`，所以登录场景大纲里的空用户名/密码
> 无需像 Python 版那样切换正则匹配器。

## 三、环境准备

```bash
# 需要 JDK 11+（本项目用 17 编译）与 Maven 3.8+
java -version
mvn -version

# 浏览器驱动：Selenium 4.6+ 自带 Selenium Manager，会自动下载匹配的 driver，无需手动装。
#   - Chrome / Edge / Firefox：装好对应浏览器即可。
#   - Safari：首次使用需执行一次开启自动化：
#       safaridriver --enable

# 安装 Allure 命令行工具（用于渲染报告，可选；也可用 mvn allure:serve）
brew install allure
```

首次运行 Maven 会自动下载全部依赖（Selenium / Cucumber / JUnit / Allure）。

## 四、运行测试

推荐用根目录的 **`run.sh`** 统一入口：

```bash
chmod +x run.sh          # 首次赋予执行权限

./run.sh                          # 默认 Chrome，跑全部场景
./run.sh -b edge                  # 用 Microsoft Edge
./run.sh -b firefox               # 用 Firefox
./run.sh -b safari                # 用 Safari

./run.sh --headless               # 无头模式（Safari 不支持，会被忽略）
./run.sh --slowmo 0               # 全速跑（每步不加延迟，适合 CI）
./run.sh --no-highlight           # 关闭元素高亮红框
./run.sh --window 1920x1080       # 自定义窗口大小

./run.sh -k 登录                   # 按场景名关键字筛选
./run.sh -t @cart                 # 按标签筛选
./run.sh -f src/test/resources/features/cart.feature  # 指定 .feature
./run.sh --clean --report         # 清历史结果 + 跑完自动打开 Allure 报告
```

也可以直接用原生 Maven 命令：

```bash
mvn test                                        # 跑全部
mvn test -Dcucumber.filter.tags="@smoke"        # 按标签
mvn test -Dcucumber.filter.name="登录"           # 按场景名关键字
mvn test -DBROWSER=firefox -DHEADLESS=true      # 换浏览器 + 无头
mvn test -Dcucumber.features=src/test/resources/features/login.feature
```

### 查看 Allure 报告

```bash
# 跑完后（结果在 reports/allure-results）：
allure serve reports/allure-results    # 一键启动本地服务并打开
# 或用 maven 插件：
mvn allure:serve
mvn allure:report                      # 生成静态报告到 target/site/allure-maven-plugin
```

> 场景失败时会**自动截图并附加到 Allure/Cucumber 报告**（见 `Hooks.java`）。
> 运行日志同时输出到控制台和 `logs/test_YYYYMMDD.log`。

## 五、如何新增一条用例（BDD 三步）

1. **写场景**：在对应 `.feature` 里加 `场景:`，用「假如/当/那么」描述行为。
2. **实现步骤**：若步骤是新句子，在 `src/test/java/com/saucedemo/steps/` 下加一个方法并加注解
   （如 `@当("...")`、`@那么("...")`）。步骤文本里的 `{string}` / `{int}` 会自动解析成方法参数。
3. **调页面对象**：步骤方法里通过注入的 `TestContext` 拿到 `driver`/页面对象，
   调用 `pages/` 里的语义化方法完成操作与断言。

> 步骤全局共享：同一句步骤文本只需定义一次，多个 `.feature` 都能复用；
> 重复定义会报 DuplicateStepDefinition。公共步骤放在 `CommonSteps.java`。

## 六、配置项（config/Settings.java）

所有配置都可用 **环境变量** 或 **`-D` 系统属性** 覆盖（系统属性优先），`run.sh` 会把参数转成这些属性：

| 配置 | key | 默认值 | 说明 |
|------|-----|--------|------|
| 站点地址 | `BASE_URL` | `https://www.saucedemo.com` | 被测站点 |
| 显式等待超时 | `SE_TIMEOUT` | `10` | 秒 |
| 无头模式 | `HEADLESS` | `false` | true=不显示窗口（Safari 不支持） |
| 慢放 | `SLOW_MO` | `500` | 每步延迟毫秒，CI 建议 0 |
| 高亮红框 | `HIGHLIGHT` | `true` | 操作元素前画红框 |
| 窗口宽 | `VIEWPORT_WIDTH` | `1280` | 像素 |
| 窗口高 | `VIEWPORT_HEIGHT` | `800` | 像素 |
| 浏览器 | `BROWSER` | `chrome` | chrome/edge/firefox/safari |

## 七、扩展练习建议

1. 补充 `CheckoutPage`（结算页）+ 一条结算 `.feature`，完成完整下单流程。
2. 用 `场景大纲` 参数化更多加购/排序组合。
3. 给场景打 `@标签` 并用 `run.sh -t` 做分组冒烟/回归。
4. 接入 CI（GitHub Actions），跑多浏览器矩阵并归档 Allure 报告。
