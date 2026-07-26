"""Android login tests. Run with: pytest -m android"""
import pytest

from pages.android.login_page import LoginPage
from utils.yaml_reader import read_yaml

USERS = read_yaml("test_data.yaml")["users"]


@pytest.mark.android
class TestAndroidLogin:
    def test_login_success(self, driver):
        page = LoginPage(driver)
        user = USERS["valid"]
        page.login(user["username"], user["password"])
        assert page.is_logged_in(), "Expected to land on the home page"

    def test_login_invalid_password(self, driver):
        page = LoginPage(driver)
        user = USERS["invalid"]
        page.login(user["username"], user["password"])
        assert not page.is_logged_in()
