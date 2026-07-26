"""Android login tests. Run with: pytest -m android"""
import pytest

from pages.android.index_page import IndexPage
from pages.android.login_page import LoginPage
from utils.yaml_reader import read_yaml


@pytest.mark.android
class TestAndroidIndex:
    def test_browser_index(self, driver):
        page = IndexPage(driver)
        page.browser_index()
        assert page.is_index_in(), "Expected to land on the index page"

