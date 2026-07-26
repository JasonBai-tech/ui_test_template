"""
BasePage —— 所有页面对象的父类（Selenium 版）。

POM（Page Object Model）思想：
    每个页面/组件是一个类；页面上的“元素定位”和“操作行为”封装成类的属性和方法，
    测试用例只调用这些语义化方法（如 login()、add_to_cart()），
    这样当页面 UI 改动时，只需改页面类，不用改所有测试。

本文件同时充当「Selenium 常用 API 速查手册」：
    每个封装方法都注明了它底层调用的原生 Selenium API、用途，以及对应的 HTML 元素样子，
    并在注释里对比了 Playwright 的等价写法，便于从 Playwright 迁移理解。

------------------------------------------------------------------------
【等待机制】Selenium 有两种等待，本项目统一用“显式等待”：
    1) 隐式等待 implicitly_wait(t)：全局给每次找元素加超时，简单但不灵活，本项目关闭(设 0)。
    2) 显式等待 WebDriverWait + expected_conditions：针对具体条件轮询等待，推荐。
       本项目所有 find/click/wait_for_* 都基于 WebDriverWait，默认超时 settings.DEFAULT_TIMEOUT(10s)。

【selector 约定】
    - 默认按 CSS 选择器解析（与 Playwright 项目里的选择器字符串完全一致，可直接复用）。
    - 以 "//" 开头或 "xpath=" 前缀的按 XPath 解析。
    HTML 示例：<input id="user-name"> 对应 "#user-name"；//input[@id='user-name'] 为 XPath。
------------------------------------------------------------------------
"""
from __future__ import annotations

import time

from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC

from config.settings import settings
from utils.logger import get_logger

log = get_logger()


class BasePage:
    def __init__(self, driver: WebDriver):
        # driver 是 Selenium 的核心对象，代表一个浏览器会话。
        # 几乎所有操作都从 driver 出发：driver.get / driver.find_element ...
        self.driver = driver
        self.timeout = settings.DEFAULT_TIMEOUT
        # 关闭隐式等待，统一使用显式等待，避免两者叠加导致等待时间不可控。
        self.driver.implicitly_wait(0)

    # ------------------------------------------------------------------
    # 内部工具
    # ------------------------------------------------------------------
    def _by(self, selector: str) -> tuple[str, str]:
        """把选择器字符串解析成 Selenium 的 (By, value) 元组。默认 CSS，"//" 或 "xpath=" 前缀为 XPath。"""
        if selector.startswith("//") or selector.startswith("(//"):
            return By.XPATH, selector
        if selector.startswith("xpath="):
            return By.XPATH, selector[len("xpath="):]
        return By.CSS_SELECTOR, selector

    def _wait(self, timeout: int | None = None) -> WebDriverWait:
        return WebDriverWait(self.driver, timeout or self.timeout)

    def _pause(self) -> None:
        """slow_mo：动作前固定延迟，方便肉眼观察。SLOW_MO=0 时不生效。"""
        if settings.SLOW_MO:
            time.sleep(settings.SLOW_MO / 1000)

    def _auto_highlight(self, element: WebElement) -> None:
        """内部辅助：操作元素前自动高亮。HIGHLIGHT 关闭时什么都不做。"""
        if settings.HIGHLIGHT:
            self._highlight_element(element)

    # ------------------------------------------------------------------
    # 一、导航类 API
    # ------------------------------------------------------------------
    def goto(self, url: str = "") -> None:
        """打开网址。 API: driver.get(url)  （对应 Playwright: page.goto）"""
        target = url or settings.BASE_URL
        log.info(f"导航到: {target}")
        self.driver.get(target)

    def reload(self) -> None:
        """刷新页面。 API: driver.refresh()"""
        self.driver.refresh()

    def go_back(self) -> None:
        """浏览器后退。 API: driver.back()"""
        self.driver.back()

    def get_title(self) -> str:
        """获取页面标题。 API: driver.title  （属性）"""
        return self.driver.title

    def get_url(self) -> str:
        """获取当前 URL。 API: driver.current_url  （属性）"""
        return self.driver.current_url

    # ------------------------------------------------------------------
    # 二、元素定位 API
    # ------------------------------------------------------------------
    def find(self, selector: str) -> WebElement:
        """定位单个元素（显式等待其出现在 DOM）。 API: WebDriverWait + presence_of_element_located

        对比 Playwright: page.locator(selector)。不同点：Selenium 返回的是“已找到的元素”，
        若页面刷新会失效(stale)；因此本类里的操作方法每次都重新 find，规避 stale 问题。
        """
        return self._wait().until(EC.presence_of_element_located(self._by(selector)))

    def find_all(self, selector: str) -> list[WebElement]:
        """定位一批元素。 API: driver.find_elements()  （找不到返回空列表，不报错）"""
        by, value = self._by(selector)
        return self.driver.find_elements(by, value)

    def find_all_has_text(self, selector: str, text: str) -> list[WebElement]:
        """先定位一批元素，再用“包含文本”过滤（相当于 Playwright 的 :has-text / filter）。

        HTML 示例（多个商品，找含 Backpack 的卡片）:
            <div class="inventory_item">...Sauce Labs Backpack...</div>
            find_all_has_text(".inventory_item", "Backpack")
        """
        return [e for e in self.find_all(selector) if text in e.text]

    # ------------------------------------------------------------------
    # 三、交互动作 API —— 每个动作前自动 slow_mo + 高亮（受 settings 控制）
    # ------------------------------------------------------------------
    def click(self, selector: str) -> None:
        """点击。 API: WebDriverWait + element_to_be_clickable + element.click()

        HTML 示例:
            <input type="submit" id="login-button" value="Login">
            <button class="btn_primary">Add to cart</button>
        """
        log.info(f"点击: {selector}")
        self._pause()
        el = self._wait().until(EC.element_to_be_clickable(self._by(selector)))
        self._auto_highlight(el)
        el.click()

    def double_click(self, selector: str) -> None:
        """双击。 API: ActionChains(driver).double_click(element)"""
        self._pause()
        el = self.find(selector)
        self._auto_highlight(el)
        ActionChains(self.driver).double_click(el).perform()

    def fill(self, selector: str, value: str) -> None:
        """填写输入框（会先清空）。 API: element.clear() + element.send_keys(value)

        HTML 示例:
            <input type="text" id="user-name" placeholder="Username">
        """
        log.info(f"填写 {selector} = {value}")
        self._pause()
        el = self.find(selector)
        self._auto_highlight(el)
        el.clear()
        el.send_keys(value)

    def type_text(self, selector: str, value: str, delay: float = 0.05) -> None:
        """逐字符输入（模拟真人打字）。 API: 循环 send_keys 单字符 + sleep"""
        self._pause()
        el = self.find(selector)
        self._auto_highlight(el)
        for ch in value:
            el.send_keys(ch)
            time.sleep(delay)

    def press(self, selector: str, key: str) -> None:
        """按键。 API: element.send_keys(Keys.XXX)

        key 例如: Enter / Tab / Escape / Arrow_Down（会转成 Keys.ENTER 等）。
        """
        self._pause()
        el = self.find(selector)
        self._auto_highlight(el)
        el.send_keys(getattr(Keys, key.upper().replace(" ", "_"), key))

    def check(self, selector: str) -> None:
        """勾选复选框/单选框（幂等：已勾选则不动）。 API: element.is_selected() + click()"""
        self._pause()
        el = self.find(selector)
        self._auto_highlight(el)
        if not el.is_selected():
            el.click()

    def uncheck(self, selector: str) -> None:
        """取消勾选（幂等）。 API: element.is_selected() + click()"""
        self._pause()
        el = self.find(selector)
        self._auto_highlight(el)
        if el.is_selected():
            el.click()

    def select_option(self, selector: str, value: str) -> None:
        """下拉框按 value 选择。 API: Select(element).select_by_value(value)

        HTML 示例:
            <select data-test="product-sort-container">
                <option value="az">Name (A to Z)</option>
                <option value="za">Name (Z to A)</option>
            </select>
        也可换用 select_by_visible_text / select_by_index。
        """
        self._pause()
        el = self.find(selector)
        self._auto_highlight(el)
        Select(el).select_by_value(value)

    def hover(self, selector: str) -> None:
        """悬停。 API: ActionChains(driver).move_to_element(element)"""
        self._pause()
        el = self.find(selector)
        self._auto_highlight(el)
        ActionChains(self.driver).move_to_element(el).perform()

    # ------------------------------------------------------------------
    # 四、读取信息 API
    # ------------------------------------------------------------------
    def text_of(self, selector: str) -> str:
        """获取元素文本。 API: element.text  （对应 Playwright: inner_text）"""
        return self.find(selector).text

    def value_of(self, selector: str) -> str:
        """获取输入框当前值。 API: element.get_attribute("value")"""
        return self.find(selector).get_attribute("value")

    def attribute_of(self, selector: str, name: str) -> str | None:
        """获取元素属性。 API: element.get_attribute(name)"""
        return self.find(selector).get_attribute(name)

    def count(self, selector: str) -> int:
        """匹配到的元素个数。 API: len(driver.find_elements(...))"""
        return len(self.find_all(selector))

    def count_has_text(self, selector: str, text: str) -> int:
        """匹配且包含指定文本的元素个数。"""
        return len(self.find_all_has_text(selector, text))

    def is_visible(self, selector: str) -> bool:
        """是否可见。 API: element.is_displayed()（元素不存在时返回 False，不报错）"""
        by, value = self._by(selector)
        els = self.driver.find_elements(by, value)
        return len(els) > 0 and els[0].is_displayed()

    def all_texts(self, selector: str) -> list[str]:
        """批量获取所有匹配元素文本。 API: [e.text for e in find_elements()]"""
        return [e.text for e in self.find_all(selector)]

    # ------------------------------------------------------------------
    # 五、显式等待 API —— 所有方法都可传 timeout(秒) 覆盖默认超时
    # ------------------------------------------------------------------
    def wait_for_visible(self, selector: str, timeout: int | None = None) -> None:
        """等待元素出现且可见。 API: visibility_of_element_located"""
        self._wait(timeout).until(EC.visibility_of_element_located(self._by(selector)))

    def wait_for_hidden(self, selector: str, timeout: int | None = None) -> None:
        """等待元素消失/隐藏。 API: invisibility_of_element_located"""
        self._wait(timeout).until(EC.invisibility_of_element_located(self._by(selector)))

    def wait_for_present(self, selector: str, timeout: int | None = None) -> None:
        """等待元素挂载到 DOM。 API: presence_of_element_located"""
        self._wait(timeout).until(EC.presence_of_element_located(self._by(selector)))

    def wait_for_url(self, url_part: str, timeout: int | None = None) -> None:
        """等待 URL 包含某片段。 API: url_contains"""
        self._wait(timeout).until(EC.url_contains(url_part))

    def wait_for_clickable(self, selector: str, timeout: int | None = None) -> None:
        """等待元素可点击。 API: element_to_be_clickable"""
        self._wait(timeout).until(EC.element_to_be_clickable(self._by(selector)))

    def sleep(self, milliseconds: int) -> None:
        """固定等待（硬 sleep）。 API: time.sleep。不推荐在正式用例里使用，仅调试观察用。"""
        time.sleep(milliseconds / 1000)

    # ------------------------------------------------------------------
    # 六、断言 API —— Selenium 无内置 expect，用 WebDriverWait 实现“带重试的断言”
    # ------------------------------------------------------------------
    def expect_visible(self, selector: str) -> None:
        """断言元素可见（超时未见则抛 TimeoutException）。"""
        self._wait().until(EC.visibility_of_element_located(self._by(selector)))

    def expect_text(self, selector: str, text: str) -> None:
        """断言元素包含文本。 API: text_to_be_present_in_element"""
        self._wait().until(EC.text_to_be_present_in_element(self._by(selector), text))

    def expect_url(self, url_part: str) -> None:
        """断言 URL 包含某片段。 API: url_contains"""
        self._wait().until(EC.url_contains(url_part))

    # ------------------------------------------------------------------
    # 七、其它常用 API
    # ------------------------------------------------------------------
    def screenshot(self, path: str) -> None:
        """截图。 API: driver.save_screenshot(path)"""
        self.driver.save_screenshot(path)

    def run_js(self, script: str, *args):
        """执行 JS。 API: driver.execute_script(script, *args)"""
        return self.driver.execute_script(script, *args)

    # ------------------------------------------------------------------
    # 八、iframe —— Selenium 需要显式 switch（对比 Playwright 的 frame_locator 无需切换）
    # ------------------------------------------------------------------
    def switch_to_frame(self, selector: str) -> None:
        """切入 iframe。 API: driver.switch_to.frame(element)"""
        self.driver.switch_to.frame(self.find(selector))

    def switch_to_default(self) -> None:
        """切回主文档。 API: driver.switch_to.default_content()"""
        self.driver.switch_to.default_content()

    # ------------------------------------------------------------------
    # 九、多标签页 / 窗口
    # ------------------------------------------------------------------
    def switch_to_tab(self, index: int):
        """按索引切换标签页。 API: driver.switch_to.window(driver.window_handles[index])"""
        self.driver.switch_to.window(self.driver.window_handles[index])
        return self.driver

    # ------------------------------------------------------------------
    # 十、可视化调试：给元素画红框，肉眼看清“定位/操作到了哪里”
    # ------------------------------------------------------------------
    def highlight(self, selector: str, duration_ms: int = 800, color: str = "red") -> None:
        """按选择器高亮元素（注入 JS 加临时 outline）。"""
        self._highlight_element(self.find(selector), duration_ms, color)

    def _highlight_element(self, element: WebElement, duration_ms: int = 800, color: str = "red") -> None:
        """给已定位到的元素加红色外框并短暂高亮。 API: driver.execute_script"""
        js = """
        var el = arguments[0], ms = arguments[1], color = arguments[2];
        if (!el) return;
        var old = el.style.outline, oldOffset = el.style.outlineOffset;
        el.style.outline = '3px solid ' + color;
        el.style.outlineOffset = '2px';
        el.scrollIntoView({block: 'center'});
        setTimeout(function () {
            el.style.outline = old;
            el.style.outlineOffset = oldOffset;
        }, ms);
        """
        try:
            self.driver.execute_script(js, element, duration_ms, color)
        except Exception:
            pass  # 高亮仅用于调试，失败不影响用例

    def click_with_highlight(self, selector: str, duration_ms: int = 600) -> None:
        """先高亮红框、再点击。演示/调试时能清楚看到点了哪里。"""
        el = self.find(selector)
        self._highlight_element(el, duration_ms=duration_ms)
        time.sleep(duration_ms / 1000)
        log.info(f"点击(高亮): {selector}")
        el.click()
