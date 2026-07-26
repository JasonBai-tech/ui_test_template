"""基于 OCR 的文字定位示例（识别算法/模型复用 RapidOCR / PaddleOCR）。

运行前提：
  1) 已安装 rapidocr-onnxruntime（见 requirements.txt）；
  2) 真机/模拟器 + Appium 已就绪，且屏幕上有对应文字。
运行：
    PLATFORM=android pytest -m ocr

说明：底层文字检测/识别算法与模型全部来自 RapidOCR 开源项目，
     本框架只在 core/ocr_locate.py 里做了封装（见其文件头声明）。
"""
import pytest

from pages.android.login_page import LoginPage


@pytest.mark.ocr
class TestOcrLocate:
    def test_text_exists(self, driver):
        """OCR 判断屏幕上是否有某段文字。"""
        page = LoginPage(driver)
        assert page.text_exists("登录"), "OCR 未在屏幕上识别到『登录』"

    def test_tap_text(self, driver):
        """OCR 找到文字并点击（无 id 控件也能点）。"""
        page = LoginPage(driver)
        assert page.tap_text("登录")

    def test_wait_text_appear(self, driver):
        """等待某段文字出现（例如等页面加载完成）。"""
        page = LoginPage(driver)
        pt = page.wait_text("首页", timeout=15)
        assert pt is not None
