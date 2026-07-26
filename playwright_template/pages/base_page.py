"""
BasePage —— 所有页面对象的父类。

POM（Page Object Model）思想：
    每个页面/组件是一个类；页面上的“元素定位”和“操作行为”封装成类的属性和方法，
    测试用例只调用这些语义化方法（如 login()、add_to_cart()），
    这样当页面 UI 改动时，只需改页面类，不用改所有测试。

本文件同时充当「Playwright 常用 API 速查手册」：
    每个封装方法都注明了它底层调用的原生 Playwright API、用途，以及对应的 HTML 元素样子。

------------------------------------------------------------------------
【默认等待时间】Playwright 的“超时”分两套，互相独立：
    1) 操作 / 导航超时：click、fill、goto、wait_for、wait_for_url 等
       —— 全局默认 30 秒(30000ms)。可用 page.set_default_timeout(ms) 修改。
    2) 断言超时：expect(...).to_xxx()
       —— 全局默认 5 秒(5000ms)。可用 page.set_default_expect_timeout(ms) 修改。

    本项目在 __init__ 中调用 set_default_timeout(settings.DEFAULT_TIMEOUT=10000)，
    把“操作/导航超时”统一改为 10 秒；expect 断言仍是默认 5 秒（如需改见下方注释）。

【自动等待 vs 显式等待】
    - 自动等待：click/fill/expect 等在超时时间内会自动轮询重试，直到元素可操作/条件成立，
      因此绝大多数场景 **不需要手动 sleep**。
    - 显式等待：当需要等某个“非操作”条件（元素消失、URL 变化、网络空闲、自定义 JS 条件）时，
      使用第五节的 wait_for_* 方法，并可通过 timeout 参数单独指定等待时长。
------------------------------------------------------------------------
"""
from __future__ import annotations

from playwright.sync_api import Page, Locator, expect

from config.settings import settings
from utils.logger import get_logger

log = get_logger()


class BasePage:
    def __init__(self, page: Page):
        # page 是 Playwright 的核心对象，代表一个浏览器标签页(Tab)。
        # 几乎所有操作都从 page 出发：page.goto / page.click / page.locator ...
        self.page = page
        # 设置“操作/导航”默认超时（毫秒）：找不到元素/无法操作时会在该时间内自动重试。
        # 默认原本是 30000ms(30s)，这里统一改为 settings.DEFAULT_TIMEOUT(10s)。
        self.page.set_default_timeout(settings.DEFAULT_TIMEOUT)
        # 如需同时修改 expect 断言超时(默认 5s)，可解开下面这行：
        # self.page.set_default_expect_timeout(settings.DEFAULT_TIMEOUT)

    # ------------------------------------------------------------------
    # 一、导航类 API
    # ------------------------------------------------------------------
    def goto(self, url: str = "") -> None:
        """打开网址。

        Playwright API: page.goto(url)
          - 会自动等待页面加载（默认等到 'load' 事件），默认超时 30s（本项目改为 10s）
          - 传相对路径时会拼接 base_url（在 conftest 中配置）
        """
        target = url or settings.BASE_URL
        log.info(f"导航到: {target}")
        self.page.goto(target)

    def reload(self) -> None:
        """刷新页面。 API: page.reload()"""
        self.page.reload()

    def go_back(self) -> None:
        """浏览器后退。 API: page.go_back()"""
        self.page.go_back()

    def get_title(self) -> str:
        """获取页面标题。 API: page.title()

        对应 HTML: <head> 里的 <title>Swag Labs</title>
        """
        return self.page.title()

    def get_url(self) -> str:
        """获取当前 URL。 API: page.url（属性，不是方法）"""
        return self.page.url

    # ------------------------------------------------------------------
    # 二、元素定位 API —— Playwright 推荐用 Locator（惰性定位，自动等待）
    # ------------------------------------------------------------------
    def locator(self, selector: str) -> Locator:
        """通用定位器。 API: page.locator(css/xpath)

        Locator 是“定位规则”而非“已找到的元素”，每次操作时才实时查找，
        因此天然规避了元素过期(stale element)问题。

        HTML 示例:
            <input id="user-name" class="input_error form_input">
            对应选择器: "#user-name" 或 ".input_error" 或 "input.form_input"
            XPath 写法: "xpath=//input[@id='user-name']"

        注意: 这里只负责“纯定位”，不再做高亮。高亮统一由交互动作(click/fill 等)
        在操作前通过 _auto_highlight() 触发，避免每次定位/读取/断言都重复画框。
        """
        return self.page.locator(selector)

    def get_by_role(self, role: str, name: str | None = None) -> Locator:
        """按 ARIA 角色定位（最推荐，贴近用户视角）。

        API: page.get_by_role("button", name="Login")
        role 例如: button / link / textbox / checkbox / heading

        HTML 示例:
            <button id="login-button">Login</button>   -> role="button",  name="Login"
            <a href="/cart.html">Cart</a>              -> role="link",    name="Cart"
            <input type="text">                        -> role="textbox"
            <h3>Products</h3>                          -> role="heading", name="Products"
        （name 匹配的是元素的“可访问名称”，通常是可见文本/aria-label）
        """
        if name is not None:
            return self.page.get_by_role(role, name=name)
        return self.page.get_by_role(role)

    def get_by_text(self, text: str) -> Locator:
        """按可见文本定位。 API: page.get_by_text("提交")

        HTML 示例:
            <div class="error-message">Epic sadface</div>  -> get_by_text("Epic sadface")
        """
        return self.page.get_by_text(text)

    def get_by_placeholder(self, text: str) -> Locator:
        """按输入框 placeholder 定位。 API: page.get_by_placeholder("Username")

        HTML 示例:
            <input placeholder="Username">   -> get_by_placeholder("Username")
        """
        return self.page.get_by_placeholder(text)

    def get_by_test_id(self, test_id: str) -> Locator:
        """按 data-test-id 定位（最稳定，不受文案/样式变化影响）。

        API: page.get_by_test_id("login-button")

        HTML 示例:
            <button data-testid="login-button">Login</button>  -> get_by_test_id("login-button")
        （默认读取 data-testid 属性；SauceDemo 用的是 data-test，可通过
          selectors.set_test_id_attribute("data-test") 修改。）
        """
        return self.page.get_by_test_id(test_id)

    # ---- 文本 / 包含 匹配（相当于 Selenium 的 contains、text() 等）----
    def get_by_text_contains(self, text: str) -> Locator:
        """按“包含文本”定位。 API: page.get_by_text(text)  (exact=False 是默认)

        HTML 示例:
            <div class="msg">Epic sadface: Username is required</div>
            get_by_text_contains("Username")  能匹配到（子串即可）
        若要“完全相等”匹配：page.get_by_text("...", exact=True)
        """
        return self.page.get_by_text(text)  # 默认 exact=False，等价于 contains

    def locator_has_text(self, selector: str, text: str) -> Locator:
        """在指定选择器基础上按“包含文本”过滤。 API: :has-text() 伪类

        用途：同一种元素有多个，用文本区分出目标那一个。
        HTML 示例（多个商品，找“Backpack”那一个的整块卡片）:
            <div class="inventory_item">...Sauce Labs Backpack...</div>
            <div class="inventory_item">...Sauce Labs Bike Light...</div>
            locator_has_text(".inventory_item", "Backpack")
        底层写法等价于: page.locator(".inventory_item:has-text('Backpack')")
        """
        return self.page.locator(f"{selector}:has-text('{text}')")

    def filter_by_text(self, selector: str, text: str) -> Locator:
        """先定位一批元素，再用文本过滤。 API: locator.filter(has_text=...)

        与 locator_has_text 效果类似，但更“面向对象”，还能反向过滤：
            .filter(has_text="x")      保留包含 x 的
            .filter(has_not_text="x")  排除包含 x 的
            .filter(has=page.locator(".icon"))  保留内部含某子元素的
        """
        return self.page.locator(selector).filter(has_text=text)

    # ------------------------------------------------------------------
    # 三、交互动作 API —— 全部自带“自动等待 + 可操作性检查”
    #     操作前会自动给元素画红框(受 settings.HIGHLIGHT 控制)，无需在脚本里手动 highlight。
    # ------------------------------------------------------------------
    def _auto_highlight(self, selector: str) -> None:
        """内部辅助：操作元素前自动高亮。HIGHLIGHT 关闭时什么都不做。"""
        if settings.HIGHLIGHT:
            self.highlight(selector)

    def click(self, selector: str) -> None:
        """点击。 API: locator.click()

        点击前 Playwright 会自动等待元素：可见、稳定(不在动画中)、可接收事件、已启用。
        （即内置自动等待，默认最长 30s，本项目 10s）

        HTML 示例:
            <input type="submit" id="login-button" value="Login">
            <button class="btn_primary">Add to cart</button>
        """
        log.info(f"点击: {selector}")
        self._auto_highlight(selector)
        self.locator(selector).click()

    def double_click(self, selector: str) -> None:
        """双击。 API: locator.dblclick()

        HTML 示例: <div class="cell" ondblclick="edit()">100</div>
        """
        self._auto_highlight(selector)
        self.locator(selector).dblclick()

    def fill(self, selector: str, value: str) -> None:
        """填写输入框（会先清空）。 API: locator.fill(value)

        与逐字符输入不同，fill 直接设值，速度快、稳定。

        HTML 示例:
            <input type="text" id="user-name" placeholder="Username">
            <textarea id="comment"></textarea>
        """
        log.info(f"填写 {selector} = {value}")
        self._auto_highlight(selector)
        self.locator(selector).fill(value)

    def type_text(self, selector: str, value: str, delay: int = 50) -> None:
        """逐字符输入（模拟真人打字，会触发键盘事件）。 API: locator.press_sequentially()

        HTML 示例（需要监听 keyup 触发联想搜索的输入框）:
            <input type="search" id="search-box">
        """
        self._auto_highlight(selector)
        self.locator(selector).press_sequentially(value, delay=delay)

    def press(self, selector: str, key: str) -> None:
        """按键。 API: locator.press("Enter") / page.keyboard.press()

        key 例如: Enter / Tab / ArrowDown / Control+A

        HTML 示例: <input id="search-box"> 输入后按回车提交
        """
        self._auto_highlight(selector)
        self.locator(selector).press(key)

    def check(self, selector: str) -> None:
        """勾选复选框/单选框。 API: locator.check()

        HTML 示例:
            <input type="checkbox" id="agree">      复选框
            <input type="radio" name="gender" value="male">  单选框
        """
        self._auto_highlight(selector)
        self.locator(selector).check()

    def uncheck(self, selector: str) -> None:
        """取消勾选。 API: locator.uncheck()

        HTML 示例: <input type="checkbox" id="agree" checked>
        """
        self._auto_highlight(selector)
        self.locator(selector).uncheck()

    def select_option(self, selector: str, value: str) -> None:
        """下拉框选择。 API: locator.select_option(value/label/index)

        HTML 示例:
            <select data-test="product-sort-container">
                <option value="az">Name (A to Z)</option>
                <option value="za">Name (Z to A)</option>
                <option value="lohi">Price (low to high)</option>
            </select>
            select_option("za") 按 value 选；也可传 label="Name (Z to A)" 或 index=1
        """
        self._auto_highlight(selector)
        self.locator(selector).select_option(value)

    def hover(self, selector: str) -> None:
        """悬停。 API: locator.hover()

        HTML 示例（悬停后才显示子菜单的场景）:
            <li class="menu-item">Products
                <ul class="submenu"> ... </ul>
            </li>
        """
        self._auto_highlight(selector)
        self.locator(selector).hover()

    # ------------------------------------------------------------------
    # 四、读取信息 API
    # ------------------------------------------------------------------
    def text_of(self, selector: str) -> str:
        """获取元素文本。 API: locator.inner_text()

        HTML 示例:
            <div class="inventory_item_name">Sauce Labs Backpack</div>
            -> 返回 "Sauce Labs Backpack"
        """
        return self.locator(selector).inner_text()

    def value_of(self, selector: str) -> str:
        """获取输入框当前值。 API: locator.input_value()

        HTML 示例:
            <input id="user-name" value="standard_user">
            -> 返回 "standard_user"（注意读的是 value 属性，不是标签内文本）
        """
        return self.locator(selector).input_value()

    def attribute_of(self, selector: str, name: str) -> str | None:
        """获取元素属性。 API: locator.get_attribute("href")

        HTML 示例:
            <a class="shopping_cart_link" href="/cart.html">
            attribute_of(".shopping_cart_link", "href") -> "/cart.html"
        """
        return self.locator(selector).get_attribute(name)

    def count(self, selector: str) -> int:
        """匹配到的元素个数。 API: locator.count()

        HTML 示例（列表页每个商品都是一个 .inventory_item）:
            <div class="inventory_item"> ... </div>
            <div class="inventory_item"> ... </div>
            count(".inventory_item") -> 2
        """
        return self.locator(selector).count()

    def is_visible(self, selector: str) -> bool:
        """是否可见。 API: locator.is_visible()

        HTML 示例:
            <span class="shopping_cart_badge">1</span>   可见 -> True
            display:none / 元素不存在                    -> False
        """
        return self.locator(selector).is_visible()

    # ------------------------------------------------------------------
    # 五、显式等待 API —— 优先靠“自动等待”，需要等“非操作条件”时才用这里
    #     所有方法都可传 timeout(毫秒) 覆盖默认超时；不传则用 __init__ 设的 10s。
    # ------------------------------------------------------------------
    def wait_for_visible(self, selector: str, timeout: int | None = None) -> None:
        """等待元素出现且可见。 API: locator.wait_for(state="visible")

        state 可选:
            "visible"  出现且可见（默认）
            "hidden"   消失/隐藏（等 loading 转圈消失常用）
            "attached" 已挂载到 DOM（不要求可见）
            "detached" 从 DOM 移除

        HTML 示例（等一个异步加载出来的提示）:
            <div class="toast success" style="display:block">保存成功</div>
        """
        self.locator(selector).wait_for(state="visible", timeout=timeout)

    def wait_for_hidden(self, selector: str, timeout: int | None = None) -> None:
        """等待元素消失/隐藏。 API: locator.wait_for(state="hidden")

        HTML 示例（等待加载遮罩消失）:
            <div class="loading-spinner">Loading...</div>  -> 消失后继续
        """
        self.locator(selector).wait_for(state="hidden", timeout=timeout)

    def wait_for_selector(self, selector: str, timeout: int | None = None) -> None:
        """等待选择器匹配到元素（page 级别的显式等待）。 API: page.wait_for_selector()

        与 locator.wait_for 类似，属较早期写法；新代码更推荐 locator.wait_for。
        """
        self.page.wait_for_selector(selector, timeout=timeout)

    def wait_for_url(self, url_part: str, timeout: int | None = None) -> None:
        """等待 URL 变化（支持通配符 glob / 正则）。 API: page.wait_for_url("**/inventory.html")

        常用于点击后页面跳转，等到目标 URL 再继续。
        """
        self.page.wait_for_url(url_part, timeout=timeout)

    def wait_for_load(self, state: str = "networkidle", timeout: int | None = None) -> None:
        """等待页面加载状态。 API: page.wait_for_load_state(state)

        state 可选:
            "load"             load 事件（默认）
            "domcontentloaded" DOM 构建完成
            "networkidle"      网络空闲(500ms 无请求)，适合等 AJAX 渲染完成
        """
        self.page.wait_for_load_state(state, timeout=timeout)

    def wait_for_function(self, expression: str, timeout: int | None = None) -> None:
        """等待自定义 JS 条件为真。 API: page.wait_for_function(js)

        当没有现成的等待条件时使用，例如等待某全局变量/DOM 状态：
            wait_for_function("() => document.querySelectorAll('.item').length >= 6")
        """
        self.page.wait_for_function(expression, timeout=timeout)

    def sleep(self, milliseconds: int) -> None:
        """固定等待（硬 sleep）。 API: page.wait_for_timeout(ms)

        相当于 time.sleep，不会轮询条件，**不推荐**在正式用例里使用，
        仅调试时偶尔用来观察页面。
        """
        self.page.wait_for_timeout(milliseconds)

    # ------------------------------------------------------------------
    # 六、断言 API —— expect() 自带自动重试(默认 5s)，是 Playwright 断言的首选
    # ------------------------------------------------------------------
    def expect_visible(self, selector: str) -> None:
        """断言元素可见。 API: expect(locator).to_be_visible()

        HTML 示例: <div data-test="error">Username is required</div>
        """
        expect(self.locator(selector)).to_be_visible()

    def expect_text(self, selector: str, text: str) -> None:
        """断言元素文本。 API: expect(locator).to_have_text() / to_contain_text()

        HTML 示例: <span class="title">Products</span>
        """
        expect(self.locator(selector)).to_contain_text(text)

    def expect_url(self, url_pattern: str) -> None:
        """断言 URL（支持正则）。 API: expect(page).to_have_url()

        传入正则字符串会被编译，例如 r".*inventory\\.html"。
        """
        import re
        expect(self.page).to_have_url(re.compile(url_pattern))

    # ------------------------------------------------------------------
    # 七、其它常用 API
    # ------------------------------------------------------------------
    def screenshot(self, path: str, full_page: bool = True) -> None:
        """截图。 API: page.screenshot(path=..., full_page=...)"""
        self.page.screenshot(path=path, full_page=full_page)

    def run_js(self, expression: str):
        """执行 JS。 API: page.evaluate("() => document.title")"""
        return self.page.evaluate(expression)

    # ------------------------------------------------------------------
    # 八、iframe（内嵌框架）—— Playwright 无需像 Selenium 那样 switch_to
    # ------------------------------------------------------------------
    def frame(self, iframe_selector: str):
        """获取 iframe 的定位器上下文，可在其上继续 .locator() 操作。

        API: page.frame_locator(iframe_selector)

        对比 Selenium:
            Selenium 需要: driver.switch_to.frame(...) / switch_to.default_content()
            Playwright 不需要切换，直接用 frame_locator 穿透，用完自动“回到”主文档。

        HTML 示例:
            <iframe id="pay-frame" src="...">
                <input id="card-no">   <!-- 在 iframe 内部 -->
            </iframe>
        用法:
            self.frame("#pay-frame").locator("#card-no").fill("6222...")
        """
        return self.page.frame_locator(iframe_selector)

    def fill_in_frame(self, iframe_selector: str, selector: str, value: str) -> None:
        """便捷方法：往 iframe 内的输入框填值。"""
        self.frame(iframe_selector).locator(selector).fill(value)

    def click_in_frame(self, iframe_selector: str, selector: str) -> None:
        """便捷方法：点击 iframe 内的元素。"""
        self.frame(iframe_selector).locator(selector).click()

    # ------------------------------------------------------------------
    # 九、多标签页 / 弹窗（相当于 Selenium 的 window handles 切换）
    # ------------------------------------------------------------------
    def click_and_get_new_tab(self, selector: str):
        """点击一个会打开新标签页/弹窗的元素，并返回新页面对象(Page)。

        API: page.expect_popup() 上下文管理器

        对比 Selenium:
            Selenium 要: driver.window_handles + driver.switch_to.window(handle)
            Playwright: 用 expect_popup() 直接捕获新开的 Page，无需管理句柄。

        用法:
            new_page = self.click_and_get_new_tab("a[target='_blank']")
            new_page.wait_for_load_state()
            print(new_page.title())
        """
        with self.page.expect_popup() as popup_info:
            self.locator(selector).click()
        return popup_info.value

    def switch_to_tab(self, index: int):
        """按索引切换到某个已打开的标签页。 API: context.pages[index]

        self.page.context.pages 是当前上下文所有打开的页面列表。
        切换后可把 self.page 指向它，后续操作都作用在该标签页。
        """
        pages = self.page.context.pages
        self.page = pages[index]
        self.page.bring_to_front()  # 置于最前
        return self.page

    # ------------------------------------------------------------------
    # 十、可视化调试：给元素画红框，肉眼看清“定位/点击到了哪里”
    # ------------------------------------------------------------------
    def highlight(self, selector: str, duration_ms: int = 800, color: str = "red") -> None:
        """在页面上给目标元素加一个红色外框并短暂高亮（注入 JS 实现）。

        原理: page.evaluate 执行 JS，给元素临时加 outline 样式，duration 后移除。
        用途: 调试/演示时直观看到脚本定位到了哪个元素。

        （另外 Playwright 自带 locator.highlight()，但那是配合 Inspector 用的，
          这里的实现能在普通有头运行时肉眼可见。）
        注意: 内部用 document.querySelector，仅支持标准 CSS 选择器；
        遇到 :has-text() 等 Playwright 特有语法会静默跳过(用 try/catch 保护)，不影响操作。
        """
        js = """
        ([sel, ms, color]) => {
            let el;
            try { el = document.querySelector(sel); } catch (e) { return; }
            if (!el) return;
            const old = el.style.outline;
            const oldOffset = el.style.outlineOffset;
            el.style.outline = '3px solid ' + color;
            el.style.outlineOffset = '2px';
            el.scrollIntoView({block: 'center'});
            setTimeout(() => {
                el.style.outline = old;
                el.style.outlineOffset = oldOffset;
            }, ms);
        }
        """
        self.page.evaluate(js, [selector, duration_ms, color])

    def click_with_highlight(self, selector: str, duration_ms: int = 600) -> None:
        """先高亮红框、再点击。演示/调试时能清楚看到点了哪里。"""
        self.highlight(selector, duration_ms=duration_ms)
        self.page.wait_for_timeout(duration_ms)  # 让红框停留一会儿再点
        log.info(f"点击(高亮): {selector}")
        self.locator(selector).click()

