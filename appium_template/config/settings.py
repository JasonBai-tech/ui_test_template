"""Centralised settings loader.

Reads ``config/config.yaml`` once and exposes helpers so the rest of the
framework never has to know where configuration lives.  The active platform can
be overridden at runtime with the ``PLATFORM`` environment variable, which makes
it easy to switch targets from CI without touching the yaml file, e.g.::

    PLATFORM=ios pytest tests/ios
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict

import yaml

CONFIG_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CONFIG_DIR.parent
CONFIG_FILE = CONFIG_DIR / "config.yaml"

SUPPORTED_PLATFORMS = ("android", "ios", "harmony")


@lru_cache(maxsize=1)
def _load() -> Dict[str, Any]:
    with CONFIG_FILE.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def get_platform() -> str:
    """Return the active platform, honouring the ``PLATFORM`` env override."""
    platform = os.getenv("PLATFORM", _load().get("platform", "android")).lower()
    if platform not in SUPPORTED_PLATFORMS:
        raise ValueError(
            f"Unsupported platform '{platform}'. "
            f"Choose one of {SUPPORTED_PLATFORMS}."
        )
    return platform


def get_appium_url() -> str:
    appium = _load().get("appium", {})
    host = os.getenv("APPIUM_HOST", appium.get("host", "127.0.0.1"))
    port = os.getenv("APPIUM_PORT", appium.get("port", 4723))
    base_path = appium.get("base_path", "/")
    return f"http://{host}:{port}{base_path}"


def get_timeouts() -> Dict[str, int]:
    return _load().get("timeouts", {"implicit": 5, "explicit": 15, "page_load": 30})


def get_capabilities(platform: str | None = None) -> Dict[str, Any]:
    """Return desired capabilities for the given (or active) platform.

    ``APPIUM_UDID`` 环境变量可在运行时覆盖设备 udid/deviceName，方便云真机
    （端口每次会话都会变）在不改 yaml 的情况下切换目标设备，例如::

        APPIUM_UDID=ys-device.effirst.com:20099 pytest tests/android
    """
    platform = (platform or get_platform()).lower()
    caps = _load().get("capabilities", {}).get(platform)
    if not caps:
        raise ValueError(f"No capabilities defined for platform '{platform}'.")
    caps = dict(caps)

    udid = os.getenv("APPIUM_UDID")
    if udid:
        caps["appium:udid"] = udid
        caps["appium:deviceName"] = udid
    return caps
