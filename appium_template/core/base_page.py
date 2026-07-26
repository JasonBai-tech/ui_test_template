"""BasePage：所有页面对象的基类，封装元素交互 + 手势滑动等常用操作。

===================================================================
一、这个类解决什么问题？
===================================================================
页面对象（Page Object）继承本类后，只需要做两件事：
  1) 声明「定位符」（class 属性，(by, value) 元组）；
  2) 声明「业务方法」（比如 login / search）。
点击、输入、等待、滑动这些底层细节全部由 BasePage 处理，测试代码保持干净。

===================================================================
二、定位符（Locator）是什么？—— 这是几乎所有方法的输入
===================================================================
统一用 ``(by, value)`` 二元组表示，第一个是定位方式，第二个是值，例如：
    (AppiumBy.ID, "com.example.app:id/btn_ok")          # Android resource-id
    (AppiumBy.ACCESSIBILITY_ID, "login")                # 无障碍 id（三端通用）

===================================================================
三、Appium 坐标系说明（滑动/点击相关，务必看懂）
===================================================================
1) 原点与方向
   屏幕左上角为原点 (0, 0)；x 轴向右增大，y 轴向下增大。
       (0,0)────────────► x
         │
         │      · (x, y)
         │
         ▼
         y
   即：越靠右 x 越大，越靠下 y 越大。右下角坐标 = (屏幕宽-1, 屏幕高-1)。

2) 单位是「像素」，不是 dp/pt
   坐标单位是设备的物理像素(px)。get_window_size() 返回的宽高也是像素，
   所以不同分辨率的机器上，同一个绝对坐标落点会不一样。
   —— 这就是为什么本类的方向方法用「百分比」而不是写死坐标。

3) 坐标从哪来 / 怎么算
   - 绝对坐标：可用 Appium Inspector、adb shell wm size、或元素的
     element.rect（{'x','y','width','height'}）获取；元素中心见 _center()。
   - 相对坐标：本类方向方法（swipe_up/down/left/right）内部先调
     get_window_size() 取屏幕尺寸，再把 0~1 的比例乘以宽/高换算成像素，
     因此无需关心具体分辨率，同一份代码可跨机型运行。

4) 坐标原点是「屏幕」而非「App 窗口」
   坐标基于整块屏幕。若存在系统状态栏/导航栏，(0,0) 仍是屏幕左上角；
   贴边操作（y 过小或过大、x 贴左右边缘）可能误触状态栏/系统手势，
   所以滑动比例不建议用满 1.0，留出安全边距。

5) 竖屏与横屏
   旋转屏幕后宽高会互换，get_window_size() 会返回当前朝向的尺寸，
   百分比方式因此仍然有效；用绝对坐标则需在旋转后重新计算。

===================================================================
四、docstring 阅读约定
===================================================================
每个方法都按「输入 / 输出 / 异常 / 示例」四段来写：
    输入：列出每个参数的名称、类型、含义、示例值。
    输出：返回值的类型与含义（标注 -> None 表示无返回值）。
    异常：可能抛出的异常（没有则省略）。
    示例：可直接照抄的调用代码。

===================================================================
五、最简整体用法
===================================================================
    from appium.webdriver.common.appiumby import AppiumBy
    from core.base_page import BasePage

    class LoginPage(BasePage):
        USERNAME = (AppiumBy.ACCESSIBILITY_ID, "username")
        LOGIN_BTN = (AppiumBy.ACCESSIBILITY_ID, "login")

        def login(self, name, pwd):
            self.input_text(self.USERNAME, name)
            self.click(self.LOGIN_BTN)

    page = LoginPage(driver)
    page.login("alice", "123456")
    page.swipe_up()                       # 向上滑一屏
    page.scroll_to_find(page.LOGIN_BTN)   # 滑动直到某元素出现
"""
from __future__ import annotations

import time
from typing import List, Optional, Tuple, Union

from appium.webdriver.webdriver import WebDriver
from appium.webdriver.webelement import WebElement
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import settings
from utils.logger import get_logger

# 定位符类型别名：一个 (定位方式, 值) 元组，例如 (AppiumBy.ID, "btn_ok")
Locator = Tuple[str, str]
logger = get_logger("page")


class BasePage:
    def __init__(self, driver: WebDriver):
        """构造页面对象。

        输入
            driver (WebDriver): 已由 driver_factory.create_driver() 创建好的
                                Appium 会话对象。
        输出
            -> None（构造函数）。
        示例
            page = LoginPage(driver)
        """
        self.driver = driver
        # 显式等待时长（秒），读取自 config.yaml 的 timeouts.explicit
        self.timeout = settings.get_timeouts().get("explicit", 15)
        self.wait = WebDriverWait(driver, self.timeout)

    # ================================================================
    # 元素查找
    # ================================================================
    def find(self, locator: Locator) -> WebElement:
        """等待元素「出现在控件树中」（不要求可见）后返回该元素。

        输入
            locator (Locator): 定位符元组，如 (AppiumBy.ID, "btn_ok")。
        输出
            -> WebElement: 找到的单个元素对象。
        异常
            TimeoutException: 在 explicit 等待时间内未找到元素时抛出。
        示例
            el = self.find(self.USERNAME)
            print(el.text)
        """
        return self.wait.until(EC.presence_of_element_located(locator))

    def find_clickable(self, locator: Locator) -> WebElement:
        """等待元素「可点击」（已可见且已启用）后返回该元素。

        输入
            locator (Locator): 定位符元组。
        输出
            -> WebElement: 处于可点击状态的元素。
        异常
            TimeoutException: 等待超时仍不可点击时抛出。
        示例
            btn = self.find_clickable(self.LOGIN_BTN)
            btn.click()
        """
        return self.wait.until(EC.element_to_be_clickable(locator))

    def find_all(self, locator: Locator) -> List[WebElement]:
        """查找所有匹配的元素。

        输入
            locator (Locator): 定位符元组。
        输出
            -> List[WebElement]: 匹配到的元素列表；一个都没有时返回 []（空列表，
                                 不抛异常）。
        示例
            items = self.find_all(self.LIST_ITEM)
            print(len(items))            # 例如 20
        """
        try:
            return self.driver.find_elements(*locator)
        except NoSuchElementException:
            return []

    # ================================================================
    # 基础操作：点击 / 输入 / 取值
    # ================================================================
    def click(self, locator: Locator) -> None:
        """点击元素（内部会先等待其变为可点击）。

        输入
            locator (Locator): 要点击的元素定位符。
        输出
            -> None。
        异常
            TimeoutException: 元素在等待时间内不可点击时抛出。
        示例
            self.click(self.LOGIN_BTN)
        """
        logger.info("click %s", locator)
        self.find_clickable(locator).click()

    def input_text(self, locator: Locator, text: str, clear: bool = True) -> None:
        """向输入框输入文本。

        输入
            locator (Locator): 目标输入框定位符。
            text (str)       : 要输入的内容，如 "alice"。
            clear (bool)     : True(默认)=先清空原内容再输入；
                               False=在原内容后追加。
        输出
            -> None。
        示例
            self.input_text(self.USERNAME, "alice")            # 清空后输入
            self.input_text(self.SEARCH, "abc", clear=False)   # 追加输入
        """
        logger.info("input %r into %s", text, locator)
        element = self.find(locator)
        if clear:
            element.clear()
        element.send_keys(text)

    def get_text(self, locator: Locator) -> str:
        """获取元素的文本内容。

        输入
            locator (Locator): 目标元素定位符。
        输出
            -> str: 元素显示的文本，如 "密码错误"；无文本时为 ""。
        示例
            msg = self.get_text(self.ERROR_MSG)
        """
        return self.find(locator).text

    def get_attribute(self, locator: Locator, name: str) -> Optional[Union[str, dict]]:
        """获取元素的某个属性值。

        输入
            locator (Locator): 目标元素定位符。
            name (str)       : 属性名，如 "enabled"/"checked"/"content-desc"/"text"。
        输出
            -> Optional[Union[str, dict]]: 属性值，多数为字符串（如 "true"/"false"），
               个别属性可能返回字典；属性不存在时为 None。
        示例
            enabled = self.get_attribute(self.LOGIN_BTN, "enabled")  # "true" / "false"
        """
        return self.find(locator).get_attribute(name)

    # ================================================================
    # 状态判断
    # ================================================================
    def is_displayed(self, locator: Locator, timeout: Optional[int] = None) -> bool:
        """判断元素是否在指定时间内「可见」。

        输入
            locator (Locator)     : 目标元素定位符。
            timeout (int | None)  : 单独指定等待秒数；None 时用全局 explicit 等待。
        输出
            -> bool: 在时限内可见返回 True，超时返回 False（不抛异常）。
        示例
            assert self.is_displayed(self.HOME_TITLE)
            if self.is_displayed(self.POPUP, timeout=2):   # 处理可能出现的弹窗
                self.click(self.POPUP_CLOSE)
        """
        wait = WebDriverWait(self.driver, timeout or self.timeout)
        try:
            wait.until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def exists(self, locator: Locator, timeout: int = 3) -> bool:
        """判断元素是否「存在于控件树」（不要求可见）。

        输入
            locator (Locator): 目标元素定位符。
            timeout (int)    : 等待秒数，默认 3 秒。
        输出
            -> bool: 存在返回 True，超时返回 False（不抛异常）。
        示例
            if self.exists(self.AD_CLOSE, timeout=2):
                self.click(self.AD_CLOSE)
        """
        wait = WebDriverWait(self.driver, timeout)
        try:
            wait.until(EC.presence_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def wait_until_visible(self, locator: Locator) -> None:
        """等待元素可见（用于强制前置条件，失败即中断用例）。

        输入
            locator (Locator): 目标元素定位符。
        输出
            -> None。
        异常
            TimeoutException: 等待超时仍不可见时抛出。
        示例
            self.wait_until_visible(self.HOME_TITLE)
        """
        self.wait.until(EC.visibility_of_element_located(locator))

    def wait_until_gone(self, locator: Locator, timeout: Optional[int] = None) -> bool:
        """等待元素「消失/不可见」，常用于等 Loading 转圈结束。

        输入
            locator (Locator)    : 目标元素定位符。
            timeout (int | None) : 等待秒数；None 时用全局 explicit 等待。
        输出
            -> bool: 已消失返回 True；超时仍在返回 False。
        示例
            self.wait_until_gone(self.LOADING)
        """
        wait = WebDriverWait(self.driver, timeout or self.timeout)
        try:
            wait.until(EC.invisibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    # ================================================================
    # 手势：滑动 / 滚动 / 拖拽 / 点击坐标 / 长按
    # ================================================================
    def get_window_size(self) -> Tuple[int, int]:
        """获取屏幕尺寸。

        输入
            无。
        输出
            -> Tuple[int, int]: (宽, 高)，单位像素，如 (1080, 2400)。
        示例
            w, h = self.get_window_size()
        """
        size = self.driver.get_window_size()
        return size["width"], size["height"]

    def swipe(self, start_x: int, start_y: int, end_x: int, end_y: int,
              duration: int = 800) -> None:
        """按绝对坐标从起点滑到终点（底层 W3C 手势，三端通用）。

        输入
            start_x (int): 起点 x 坐标（像素）。
            start_y (int): 起点 y 坐标（像素）。
            end_x (int)  : 终点 x 坐标（像素）。
            end_y (int)  : 终点 y 坐标（像素）。
            duration(int): 滑动耗时（毫秒），默认 800；越大滑得越慢、惯性越小。
        输出
            -> None。
        示例
            self.swipe(500, 1500, 500, 500)          # 从下往上滑
        """
        logger.info("swipe (%s,%s)->(%s,%s) %sms", start_x, start_y, end_x, end_y, duration)
        self.driver.swipe(start_x, start_y, end_x, end_y, duration)

    def _swipe_by_percent(self, sx: float, sy: float, ex: float, ey: float,
                          duration: int) -> None:
        """内部方法：按屏幕百分比换算成坐标后滑动，自动适配分辨率。

        输入
            sx, sy (float): 起点占屏幕宽/高的比例，取值 0~1。
            ex, ey (float): 终点占屏幕宽/高的比例，取值 0~1。
            duration (int): 滑动耗时（毫秒）。
        输出
            -> None。
        """
        w, h = self.get_window_size()
        self.swipe(int(w * sx), int(h * sy), int(w * ex), int(h * ey), duration)

    def swipe_up(self, distance: float = 0.5, duration: int = 800) -> None:
        """向上滑动（手指上移，内容上滚 = 看后面的内容）。

        输入
            distance (float): 滑动距离占屏幕高度的比例，0~1，默认 0.5。
            duration (int)  : 滑动耗时（毫秒），默认 800。
        输出
            -> None。

        distance 是怎么换算成「滑多远」的？（这就是为什么 0.5=半屏、0.8=大半屏）
            滑动始终以屏幕竖直中点(0.5)为中心、上下对称展开：
                起点 y = 0.5 + distance/2   （中点偏下方）
                终点 y = 0.5 - distance/2   （中点偏上方）
            所以手指实际经过的竖直跨度 = 起点 - 终点 = distance（占屏幕高度的比例）。
            即：distance 传多少，就滑屏幕高度的百分之多少。
              - distance=0.5 -> 从 0.75 滑到 0.25，跨度 0.5，正好半个屏幕高 => 半屏
              - distance=0.8 -> 从 0.90 滑到 0.10，跨度 0.8，接近整屏高    => 大半屏
            distance 越大滑得越多，但别用满 1.0，太靠边缘容易误触系统手势/状态栏。
        示例
            self.swipe_up()          # 上滑半屏（跨度 = 屏幕高的 50%）
            self.swipe_up(0.8)       # 上滑大半屏（跨度 = 屏幕高的 80%）
        """
        center = 0.5
        self._swipe_by_percent(center, 0.5 + distance / 2,
                               center, 0.5 - distance / 2, duration)

    def swipe_down(self, distance: float = 0.5, duration: int = 800) -> None:
        """向下滑动（手指下移，内容下滚 = 回到前面/下拉刷新）。

        输入
            distance (float): 滑动距离占屏幕高度的比例，0~1，默认 0.5。
            duration (int)  : 滑动耗时（毫秒），默认 800。
        输出
            -> None。
        示例
            self.swipe_down()        # 下拉刷新常用
        """
        center = 0.5
        self._swipe_by_percent(center, 0.5 - distance / 2,
                               center, 0.5 + distance / 2, duration)

    def swipe_left(self, distance: float = 0.6, duration: int = 800) -> None:
        """向左滑动（常用于 Banner 轮播、切换 Tab）。

        输入
            distance (float): 滑动距离占屏幕宽度的比例，0~1，默认 0.6。
            duration (int)  : 滑动耗时（毫秒），默认 800。
        输出
            -> None。
        示例
            self.swipe_left()
        """
        middle = 0.5
        self._swipe_by_percent(0.5 + distance / 2, middle,
                               0.5 - distance / 2, middle, duration)

    def swipe_right(self, distance: float = 0.6, duration: int = 800) -> None:
        """向右滑动（常用于返回、切换 Tab）。

        输入
            distance (float): 滑动距离占屏幕宽度的比例，0~1，默认 0.6。
            duration (int)  : 滑动耗时（毫秒），默认 800。
        输出
            -> None。
        示例
            self.swipe_right()
        """
        middle = 0.5
        self._swipe_by_percent(0.5 - distance / 2, middle,
                               0.5 + distance / 2, middle, duration)

    def scroll_to_find(self, locator: Locator, direction: str = "up",
                       max_swipes: int = 10) -> bool:
        """反复滑动，直到目标元素出现在页面上（长列表里找元素的利器）。

        输入
            locator (Locator) : 要查找的目标元素定位符。
            direction (str)   : 滑动方向 "up"/"down"/"left"/"right"，
                                默认 "up"（向下翻内容）。
            max_swipes (int)  : 最多滑动次数，防止死循环，默认 10。
        输出
            -> bool: 找到返回 True；滑到上限仍没找到返回 False。
        示例
            assert self.scroll_to_find(self.SUBMIT_BTN)
            self.scroll_to_find(self.ITEM, direction="up", max_swipes=15)
        """
        swipe_fn = {
            "up": self.swipe_up,
            "down": self.swipe_down,
            "left": self.swipe_left,
            "right": self.swipe_right,
        }.get(direction, self.swipe_up)

        for i in range(max_swipes):
            if self.exists(locator, timeout=1):
                logger.info("scroll_to_find hit after %s swipe(s)", i)
                return True
            swipe_fn()
        return self.exists(locator, timeout=1)

    def tap(self, x: int, y: int, duration: Optional[int] = None) -> None:
        """在指定坐标点击一下；传 duration(毫秒) 即变成长按。

        输入
            x (int)              : 点击点 x 坐标（像素）。
            y (int)              : 点击点 y 坐标（像素）。
            duration (int | None): 按住时长（毫秒）；传了就是长按，
                                   None(默认)就是普通点击。
        输出
            -> None。
        示例
            self.tap(200, 400)              # 普通点击坐标
            self.tap(200, 400, 1200)        # 长按坐标 1.2 秒
        """
        logger.info("tap (%s,%s) duration=%s", x, y, duration)
        self.driver.tap([(x, y)], duration)

    def _center(self, locator: Locator) -> Tuple[int, int]:
        """内部方法：计算某元素的中心坐标。

        输入
            locator (Locator): 目标元素定位符。
        输出
            -> Tuple[int, int]: 元素中心点 (x, y)，单位像素。
        """
        el = self.find(locator)
        rect = el.rect  # {'x','y','width','height'}
        return rect["x"] + rect["width"] // 2, rect["y"] + rect["height"] // 2

    def long_press(self, locator: Locator, duration: int = 1000) -> None:
        """长按某个元素（用于弹出菜单、拖动排序等场景）。

        输入
            locator (Locator): 要长按的元素定位符。
            duration (int)   : 按住时长（毫秒），默认 1000（1 秒）。
        输出
            -> None。
        示例
            self.long_press(self.MESSAGE_ITEM)
        """
        x, y = self._center(locator)
        logger.info("long_press %s at (%s,%s) %sms", locator, x, y, duration)
        self.driver.tap([(x, y)], duration)

    def drag_and_drop(self, source: Locator, target: Locator) -> None:
        """把 source 元素拖拽到 target 元素位置。

        输入
            source (Locator): 被拖动元素的定位符。
            target (Locator): 目标位置元素的定位符。
        输出
            -> None。
        示例
            self.drag_and_drop(self.CARD_A, self.TRASH)
        """
        src = self.find(source)
        dst = self.find(target)
        logger.info("drag %s -> %s", source, target)
        self.driver.drag_and_drop(src, dst)

    # ================================================================
    # 平台专属高级手势（通过 execute_script 调 mobile: 命令）
    # ================================================================
    # 说明：这些是各平台原生驱动提供的高级手势，比通用 W3C swipe 更精准、更贴近
    #   系统行为，但「不跨平台」——Android 用 mobile:scrollGesture/pinch*Gesture，
    #   iOS 用 mobile:scroll/pinch。调用前请确保当前平台匹配，否则会抛异常。
    def _bounds(self, locator: Optional[Locator]) -> dict:
        """内部方法：返回手势作用区域 {left, top, width, height}。

        输入
            locator (Locator | None): 指定元素则取该元素区域；None 则取整屏。
        输出
            -> dict: {"left","top","width","height"}，单位像素。
        """
        if locator is not None:
            r = self.find(locator).rect
            return {"left": r["x"], "top": r["y"],
                    "width": r["width"], "height": r["height"]}
        w, h = self.get_window_size()
        return {"left": 0, "top": 0, "width": w, "height": h}

    def android_scroll_gesture(self, direction: str = "down",
                               percent: float = 1.0,
                               locator: Optional[Locator] = None,
                               speed: Optional[int] = None) -> bool:
        """【Android】滚动手势 mobile: scrollGesture。

        输入
            direction (str)         : 滚动方向 "up"/"down"/"left"/"right"，默认 "down"。
            percent (float)         : 滚动幅度，作用区域尺寸的倍数，>0，默认 1.0(一屏)。
            locator (Locator | None): 滚动作用的区域，指定元素则在该元素内滚动；
                                      None 时对整屏滚动。
            speed (int | None)      : 滚动速度(px/s)，None 用驱动默认值。
        输出
            -> bool: True 表示还能继续沿该方向滚动；False 表示已到边界。
        异常
            仅在 Android(UiAutomator2) 上可用，其他平台调用会抛 WebDriverException。
        示例
            self.android_scroll_gesture("down")                 # 整屏向下滚一屏
            self.android_scroll_gesture("up", percent=0.5, locator=self.LIST)
        """
        params = {"direction": direction, "percent": percent, **self._bounds(locator)}
        if speed is not None:
            params["speed"] = speed
        logger.info("mobile: scrollGesture %s", params)
        return bool(self.driver.execute_script("mobile: scrollGesture", params))

    def android_pinch_open(self, percent: float = 0.75,
                           locator: Optional[Locator] = None,
                           speed: Optional[int] = None) -> None:
        """【Android】双指张开=放大 mobile: pinchOpenGesture。

        输入
            percent (float)         : 缩放幅度，0~1，越大放得越多，默认 0.75。
            locator (Locator | None): 缩放作用区域，None 为整屏。
            speed (int | None)      : 手势速度(px/s)，None 用默认。
        输出
            -> None。
        异常
            仅 Android 可用。
        示例
            self.android_pinch_open(0.8, locator=self.MAP)   # 在地图上放大
        """
        params = {"percent": percent, **self._bounds(locator)}
        if speed is not None:
            params["speed"] = speed
        logger.info("mobile: pinchOpenGesture %s", params)
        self.driver.execute_script("mobile: pinchOpenGesture", params)

    def android_pinch_close(self, percent: float = 0.75,
                            locator: Optional[Locator] = None,
                            speed: Optional[int] = None) -> None:
        """【Android】双指捏合=缩小 mobile: pinchCloseGesture。

        输入
            percent (float)         : 缩放幅度，0~1，越大缩得越多，默认 0.75。
            locator (Locator | None): 缩放作用区域，None 为整屏。
            speed (int | None)      : 手势速度(px/s)，None 用默认。
        输出
            -> None。
        异常
            仅 Android 可用。
        示例
            self.android_pinch_close(0.8, locator=self.MAP)  # 在地图上缩小
        """
        params = {"percent": percent, **self._bounds(locator)}
        if speed is not None:
            params["speed"] = speed
        logger.info("mobile: pinchCloseGesture %s", params)
        self.driver.execute_script("mobile: pinchCloseGesture", params)

    def ios_scroll(self, direction: str = "down",
                   locator: Optional[Locator] = None) -> None:
        """【iOS】滚动手势 mobile: scroll。

        输入
            direction (str)         : 滚动方向 "up"/"down"/"left"/"right"，默认 "down"。
            locator (Locator | None): 指定在某个可滚动元素内滚动；None 为当前屏幕。
        输出
            -> None。
        异常
            仅在 iOS(XCUITest) 上可用，其他平台调用会抛 WebDriverException。
        示例
            self.ios_scroll("down")                       # 屏幕向下滚
            self.ios_scroll("up", locator=self.TABLE)     # 在表格内向上滚
        """
        params: dict = {"direction": direction}
        if locator is not None:
            params["elementId"] = self.find(locator).id
        logger.info("mobile: scroll %s", params)
        self.driver.execute_script("mobile: scroll", params)

    def ios_pinch(self, scale: float, velocity: float = 1.0,
                  locator: Optional[Locator] = None) -> None:
        """【iOS】缩放手势 mobile: pinch。

        输入
            scale (float)           : 缩放比例。>1 放大(如 2.0)，0~1 缩小(如 0.5)。
            velocity (float)        : 缩放速度，默认 1.0；缩小时通常传负速度更自然。
            locator (Locator | None): 指定在某元素上缩放；None 为当前屏幕。
        输出
            -> None。
        异常
            仅 iOS 可用。
        示例
            self.ios_pinch(2.0, locator=self.MAP)          # 放大到 2 倍
            self.ios_pinch(0.5, velocity=-1.0, locator=self.MAP)  # 缩小到一半
        """
        params: dict = {"scale": scale, "velocity": velocity}
        if locator is not None:
            params["elementId"] = self.find(locator).id
        logger.info("mobile: pinch %s", params)
        self.driver.execute_script("mobile: pinch", params)

    # ================================================================
    # 上下文切换：H5 / 混合(Hybrid)App / 小程序
    # ================================================================
    # 说明：原生控件、H5 页面、小程序页面分处不同「上下文(context)」。
    #   - 原生上下文名固定为 "NATIVE_APP"。
    #   - 每个 WebView(H5/小程序) 是一个独立上下文，名字形如
    #     "WEBVIEW_com.example.app" 或 "WEBVIEW_0"。
    # 切换到 WebView 后，定位符要改用 selenium 的 By（CSS/XPath 等），
    # 例如 (By.CSS_SELECTOR, "#submit")，本类的 find/click/input_text 依旧可用。
    def get_contexts(self) -> List[str]:
        """列出当前所有可用的上下文名。

        输入
            无。
        输出
            -> List[str]: 上下文名列表，如
               ["NATIVE_APP", "WEBVIEW_com.example.app"]。
        示例
            print(self.get_contexts())
        """
        return list(self.driver.contexts)

    def current_context(self) -> str:
        """获取当前所处的上下文名。

        输入
            无。
        输出
            -> str: 当前上下文，如 "NATIVE_APP" 或 "WEBVIEW_xxx"。
        示例
            assert self.current_context() == "NATIVE_APP"
        """
        return self.driver.current_context

    def switch_to_webview(self, context_name: Optional[str] = None,
                          timeout: int = 10) -> str:
        """切换到 WebView 上下文（H5 页面 / 小程序页面所在的上下文）。

        输入
            context_name (str | None): 指定要切换到的上下文名；None(默认)时
                                       自动等待并选择第一个 WEBVIEW_* 上下文。
            timeout (int)            : 等待 WebView 出现的秒数，默认 10。
        输出
            -> str: 实际切换到的上下文名。
        异常
            TimeoutException: 在 timeout 内没有出现任何 WebView 上下文时抛出。
        示例
            self.switch_to_webview()                       # 自动切到第一个 H5
            self.switch_to_webview("WEBVIEW_com.x.app")    # 切到指定 WebView
        """
        deadline = time.time() + timeout
        target = context_name
        while target is None and time.time() < deadline:
            webviews = [c for c in self.driver.contexts if "WEBVIEW" in c]
            if webviews:
                target = webviews[0]
                break
            time.sleep(0.5)
        if target is None:
            raise TimeoutException(
                f"未在 {timeout}s 内发现 WebView 上下文，"
                f"当前可用: {list(self.driver.contexts)}")
        logger.info("switch context -> %s", target)
        self.driver.switch_to.context(target)
        return target

    def switch_to_native(self) -> None:
        """切回原生上下文 NATIVE_APP。

        输入
            无。
        输出
            -> None。
        示例
            self.switch_to_native()
        """
        logger.info("switch context -> NATIVE_APP")
        self.driver.switch_to.context("NATIVE_APP")

    # ================================================================
    # 设备 / 系统交互
    # ================================================================
    def hide_keyboard(self) -> None:
        """收起软键盘（无键盘可收时静默忽略，不会报错）。

        输入
            无。
        输出
            -> None。
        示例
            self.input_text(self.SEARCH, "abc")
            self.hide_keyboard()
        """
        try:
            self.driver.hide_keyboard()
        except Exception:  # 没有键盘可收时忽略
            logger.info("hide_keyboard skipped (no keyboard shown)")

    def back(self) -> None:
        """返回上一页（Android 为系统返回键；iOS 走导航返回）。

        输入
            无。
        输出
            -> None。
        示例
            self.back()
        """
        self.driver.back()

    def sleep(self, seconds: float) -> None:
        """强制等待固定秒数（不推荐常用，优先用显式等待；仅用于动画/过渡）。

        输入
            seconds (float): 等待秒数，如 1.5。
        输出
            -> None。
        示例
            self.sleep(1.5)
        """
        time.sleep(seconds)

    def screenshot(self, path: str) -> None:
        """把当前屏幕截图保存到指定路径（png）。

        输入
            path (str): 保存路径，如 "reports/screenshots/home.png"。
        输出
            -> None（图片写入到磁盘）。
        示例
            self.screenshot("reports/screenshots/home.png")
        """
        self.driver.get_screenshot_as_file(path)

    # ================================================================
    # 基于图像的定位（模板匹配 / 特征点匹配）
    # ------------------------------------------------------------
    # 说明：当控件没有可用的 id/文本（如 Canvas 绘制、游戏、图表、验证码图标等）
    #   时，可用"截图找图"的方式定位。底层图像匹配算法全部复用 Airtest 开源项目
    #   （见 core/image_match.py 顶部声明），本类只负责：截屏 -> 调用匹配 ->
    #   把命中的像素坐标换算回 driver 的逻辑坐标，供 tap 使用。
    # ================================================================
    def _screenshot_cv(self):
        """内部方法：截取当前屏幕并解码为 OpenCV BGR ndarray。

        输出
            -> np.ndarray: 当前屏幕截图（像素级，可能比逻辑尺寸大，高分屏尤甚）。
        """
        import cv2                       # 延迟导入：未装图像依赖时不影响其他功能
        import numpy as np
        png = self.driver.get_screenshot_as_png()
        arr = np.frombuffer(png, np.uint8)
        return cv2.imdecode(arr, cv2.IMREAD_COLOR)

    def _pixel_to_logical(self, x: int, y: int, shot) -> Tuple[int, int]:
        """内部方法：把"截图像素坐标"换算成"driver 逻辑坐标"。

        高分屏上截图分辨率通常大于 get_window_size() 的逻辑尺寸，
        直接拿匹配到的像素坐标去 tap 会点偏，这里按比例缩放修正。

        输入
            x, y (int): 匹配到的中心点在截图里的像素坐标。
            shot      : 截图 ndarray，用来读取截图的像素宽高。
        输出
            -> Tuple[int, int]: 逻辑坐标 (x, y)，可直接传给 tap()。
        """
        shot_h, shot_w = shot.shape[:2]
        win_w, win_h = self.get_window_size()
        return int(x * win_w / shot_w), int(y * win_h / shot_h)

    def find_image(self, template_path: str, threshold: float = 0.8,
                   method: str = "template",
                   feature: str = "sift") -> Optional[Tuple[int, int]]:
        """在当前屏幕里找一张模板图，返回其中心点的 driver 逻辑坐标。

        输入
            template_path (str): 模板图片路径（提前裁好的小图 png）。
            threshold (float)  : 置信度阈值 0~1，默认 0.8。
            method (str)       : "template"=模板匹配(快，要求同分辨率)；
                                 "feature"=特征点匹配(抗缩放/旋转)。
            feature (str)      : method="feature" 时的算法名，默认 "sift"，
                                 可选 sift/surf/brief/kaze/brisk/akaze/orb。
        输出
            -> Tuple[int, int] | None: 命中返回中心点逻辑坐标 (x, y)，否则 None。
        示例
            pt = self.find_image("data/images/login_btn.png")
            if pt: self.tap(*pt)
        """
        from core.image_match import imread, match_template, match_feature
        source = self._screenshot_cv()
        search = imread(template_path)
        if method == "feature":
            result = match_feature(source, search, method=feature, threshold=threshold)
        else:
            result = match_template(source, search, threshold=threshold)
        if not result:
            return None
        px, py = result["result"]
        return self._pixel_to_logical(px, py, source)

    def image_exists(self, template_path: str, threshold: float = 0.8,
                     method: str = "template", feature: str = "sift") -> bool:
        """判断某张模板图当前是否出现在屏幕上。

        输入
            同 find_image。
        输出
            -> bool: 找到返回 True，否则 False。
        示例
            assert self.image_exists("data/images/logo.png")
        """
        return self.find_image(template_path, threshold, method, feature) is not None

    def wait_image(self, template_path: str, timeout: Optional[int] = None,
                   interval: float = 1.0, threshold: float = 0.8,
                   method: str = "template",
                   feature: str = "sift") -> Optional[Tuple[int, int]]:
        """轮询等待某张模板图出现，返回其中心点逻辑坐标。

        输入
            template_path (str): 模板图片路径。
            timeout (int | None): 最长等待秒数；None 用全局 explicit 等待。
            interval (float)    : 每次重试间隔秒数，默认 1.0。
            threshold/method/feature: 同 find_image。
        输出
            -> Tuple[int, int] | None: 超时前找到返回坐标，否则 None。
        示例
            pt = self.wait_image("data/images/home_icon.png", timeout=20)
        """
        deadline = time.time() + (timeout or self.timeout)
        while time.time() < deadline:
            pt = self.find_image(template_path, threshold, method, feature)
            if pt is not None:
                return pt
            time.sleep(interval)
        return None

    def tap_image(self, template_path: str, threshold: float = 0.8,
                  method: str = "template", feature: str = "sift") -> bool:
        """找到模板图并点击其中心；找不到返回 False。

        输入
            同 find_image。
        输出
            -> bool: 找到并点击返回 True，否则 False。
        示例
            assert self.tap_image("data/images/login_btn.png")
        """
        pt = self.find_image(template_path, threshold, method, feature)
        if pt is None:
            logger.info("tap_image miss: %s", template_path)
            return False
        self.tap(*pt)
        return True

    # ================================================================
    # 基于 OCR 的文字定位（识别算法/模型复用 RapidOCR / PaddleOCR）
    # ------------------------------------------------------------
    # 说明：当控件没有 id、但屏幕上有可见文字（如"登录""同意并继续"）时，可用
    #   OCR 识别文字并点击。底层 OCR 算法与模型全部复用 RapidOCR 开源项目
    #   （见 core/ocr_locate.py 顶部声明），本类只负责：截屏 -> 识别 ->
    #   把命中文字的像素坐标换算回 driver 逻辑坐标，供 tap 使用。
    # ================================================================
    def find_text(self, keyword: str, match: str = "contains",
                  ignore_case: bool = True,
                  min_score: float = 0.5) -> Optional[Tuple[int, int]]:
        """OCR 识别当前屏幕，找到含关键词的文字，返回其中心逻辑坐标。

        输入
            keyword (str)     : 要找的文字，如 "登录" / "Login"。
            match (str)       : "contains"(默认,子串包含) 或 "exact"(完全相等)。
            ignore_case (bool): 是否忽略大小写，默认 True。
            min_score (float) : 识别置信度下限，默认 0.5。
        输出
            -> Tuple[int, int] | None: 命中返回中心逻辑坐标 (x, y)，否则 None。
        示例
            pt = self.find_text("登录")
            if pt: self.tap(*pt)
        """
        from core.ocr_locate import find_text as ocr_find_text
        source = self._screenshot_cv()
        px_py = ocr_find_text(source, keyword, match=match,
                              ignore_case=ignore_case, min_score=min_score)
        if px_py is None:
            return None
        return self._pixel_to_logical(px_py[0], px_py[1], source)

    def text_exists(self, keyword: str, match: str = "contains",
                    ignore_case: bool = True, min_score: float = 0.5) -> bool:
        """判断屏幕上是否出现某段文字（OCR）。

        输入
            同 find_text。
        输出
            -> bool: 找到返回 True，否则 False。
        示例
            assert self.text_exists("欢迎")
        """
        return self.find_text(keyword, match, ignore_case, min_score) is not None

    def wait_text(self, keyword: str, timeout: Optional[int] = None,
                  interval: float = 1.0, match: str = "contains",
                  ignore_case: bool = True,
                  min_score: float = 0.5) -> Optional[Tuple[int, int]]:
        """轮询等待某段文字出现（OCR），返回其中心逻辑坐标。

        输入
            keyword (str)       : 要等的文字。
            timeout (int | None): 最长等待秒数；None 用全局 explicit 等待。
            interval (float)    : 每次重试间隔秒数，默认 1.0。
            match/ignore_case/min_score: 同 find_text。
        输出
            -> Tuple[int, int] | None: 超时前找到返回坐标，否则 None。
        示例
            pt = self.wait_text("首页", timeout=20)
        """
        deadline = time.time() + (timeout or self.timeout)
        while time.time() < deadline:
            pt = self.find_text(keyword, match, ignore_case, min_score)
            if pt is not None:
                return pt
            time.sleep(interval)
        return None

    def tap_text(self, keyword: str, match: str = "contains",
                 ignore_case: bool = True, min_score: float = 0.5) -> bool:
        """OCR 找到含关键词的文字并点击其中心；找不到返回 False。

        输入
            同 find_text。
        输出
            -> bool: 找到并点击返回 True，否则 False。
        示例
            assert self.tap_text("登录")
        """
        pt = self.find_text(keyword, match, ignore_case, min_score)
        if pt is None:
            logger.info("tap_text miss: %r", keyword)
            return False
        self.tap(*pt)
        return True
