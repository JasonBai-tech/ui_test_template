# UI 测试框架模板库

一个包含多种主流UI测试框架的模板仓库，帮助你快速启动自动化测试项目。

---

## 📚 模板列表

| 模板名称 | 技术栈 | 适用场景 |
| :--- | :--- | :--- |
| [appium_template](./appium_template) | Appium + Python + Pytest | 移动端（Android/iOS/HarmonyOS）自动化测试 |
| [playwright_template](./playwright_template) | Playwright + Python + Pytest | Web端自动化测试 |
| [cucumber_playwright_template](./cucumber_playwright_template) | Playwright + Python + Cucumber | BDD风格的Web端自动化测试 |
| [cucumber_playwright_java_template](./cucumber_playwright_java_template) | Playwright + Java + Cucumber | BDD风格的Web端自动化测试（Java版本） |

---

## 📁 项目结构

```
ui_test_template/
├── appium_template/              # Appium移动端测试模板
│   ├── config/                   # 配置文件
│   ├── core/                     # 核心模块（BasePage、DriverFactory等）
│   ├── pages/                    # 页面对象（Android/iOS/HarmonyOS）
│   ├── tests/                    # 测试用例
│   └── utils/                    # 工具类
├── playwright_template/          # Playwright Web测试模板
│   ├── config/                   # 配置文件
│   ├── pages/                    # 页面对象
│   ├── tests/                    # 测试用例
│   └── utils/                    # 工具类
├── cucumber_playwright_template/ # Cucumber + Playwright BDD模板（Python）
│   ├── features/                 # 特性文件（.feature）
│   ├── pages/                    # 页面对象
│   └── utils/                    # 工具类
├── cucumber_playwright_java_template/ # Cucumber + Playwright BDD模板（Java）
│   └── src/                      # Java源代码
├── images/                       # 资源图片
│   └── pay.jpg                   # 微信收款码
├── LICENSE                       # Apache 2.0 许可证
└── README.md                     # 项目说明文档
```

---

## 🚀 快速开始

### Appium 模板
```bash
cd appium_template
pip install -r requirements.txt
pytest
```

### Playwright 模板
```bash
cd playwright_template
pip install -r requirements.txt
playwright install
pytest
```

### Cucumber Playwright Python 模板
```bash
cd cucumber_playwright_template
pip install -r requirements.txt
playwright install
python run.py
```

### Cucumber Playwright Java 模板
```bash
cd cucumber_playwright_java_template
mvn test
```

---

## 🌟 特性

- ✅ **Page Object Model (POM)** - 采用页面对象模式，提高代码复用性
- ✅ **配置化管理** - 支持通过配置文件灵活调整测试参数
- ✅ **日志记录** - 完善的日志系统，便于问题排查
- ✅ **报告生成** - 支持生成测试报告（Allure/Html）
- ✅ **BDD支持** - 提供Cucumber BDD模板，便于团队协作

---

## 🤝 贡献

欢迎提交Issue和Pull Request！

---

## 💰 求打赏

如果这个项目对你有帮助，欢迎打赏支持！

![微信收款码](./images/pay.jpg)

---

## 📜 许可证

本项目采用 Apache 2.0 许可证，详见 [LICENSE](./LICENSE) 文件。

```
Copyright 2026 UI Test Template Contributors

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```
