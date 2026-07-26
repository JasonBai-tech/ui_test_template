"""基于图像匹配的定位示例（算法复用 Airtest）。

运行前提：
  1) 已安装 airtest（见 requirements.txt）；
  2) data/images/ 下放好模板图（如 login_btn.png）；
  3) 真机/模拟器 + Appium 已就绪。
运行：
    PLATFORM=android pytest -m image

说明：底层模板匹配 / 特征点匹配算法全部来自 Airtest 开源项目，
     本框架只在 core/image_match.py 里做了封装（见其文件头声明）。
"""
import pytest

from pages.android.login_page import LoginPage

TEMPLATE = "data/images/login_btn.png"


@pytest.mark.image
class TestImageLocate:
    def test_tap_by_template_matching(self, driver):
        """模板匹配：截图找按钮图并点击（要求与模板同分辨率/缩放）。"""
        page = LoginPage(driver)
        assert page.image_exists(TEMPLATE), "模板匹配未找到目标图"
        assert page.tap_image(TEMPLATE)

    def test_tap_by_feature_matching(self, driver):
        """特征点匹配：抗缩放/旋转，适合不同分辨率机型。"""
        page = LoginPage(driver)
        pt = page.find_image(TEMPLATE, method="feature", feature="sift")
        assert pt is not None, "特征点匹配未找到目标图"
        page.tap(*pt)

    def test_wait_image_appear(self, driver):
        """等待某张图出现（例如等首页图标加载完成）。"""
        page = LoginPage(driver)
        pt = page.wait_image(TEMPLATE, timeout=15)
        assert pt is not None
