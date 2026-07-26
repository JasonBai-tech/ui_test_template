"""Shared pytest fixtures.

The ``driver`` fixture builds one Appium session per test, and attaches a
screenshot to the test on failure.  Markers (android/ios/harmony) let you run a
platform subset, e.g.::

    pytest -m android
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from config import settings
from core.driver_factory import create_driver

SHOT_DIR = Path(__file__).resolve().parent.parent / "reports" / "screenshots"
SHOT_DIR.mkdir(parents=True, exist_ok=True)


@pytest.fixture()
def driver():
    drv = create_driver()
    yield drv
    drv.quit()


@pytest.fixture()
def platform() -> str:
    return settings.get_platform()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture a screenshot when a test using the ``driver`` fixture fails."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        drv = item.funcargs.get("driver")
        if drv is not None:
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name = f"{item.name}_{stamp}.png"
            try:
                drv.get_screenshot_as_file(str(SHOT_DIR / name))
            except Exception:  # never let screenshotting break the report
                pass
