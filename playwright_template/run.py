#!/usr/bin/env python
"""项目统一运行入口。

把「选浏览器 / 有头无头 / 慢放 / 筛选用例 / 出 Allure 报告」这些常用操作
封装成一个脚本，避免每次都记一长串 pytest 命令。

------------------------------------------------------------------------
用法示例：
    python run.py                       # 默认 Chrome，跑全部用例
    python run.py -b edge               # 用 Microsoft Edge
    python run.py -b firefox            # 用 Firefox
    python run.py -b safari             # 用 Safari(WebKit 内核)
    python run.py -b chromium           # 用 Playwright 自带 Chromium
    python run.py --headless            # 无头模式（不显示窗口）
    python run.py --slowmo 0            # 全速跑（每步不加延迟）
    python run.py -k login              # 只跑名字里含 login 的用例
    python run.py --window 1920x1080    # 自定义窗口大小
    python run.py tests/test_cart.py    # 指定文件/目录/用例
    python run.py -b firefox --report   # 跑完自动打开 Allure 报告
    python run.py --clean               # 先清空历史 Allure 结果再跑
------------------------------------------------------------------------

浏览器说明：
    friendly 名称  ->  pytest 引擎 + channel
    chrome        ->  chromium + channel=chrome   (系统 Google Chrome)
    edge          ->  chromium + channel=msedge   (系统 Microsoft Edge)
    chromium      ->  chromium (无 channel)        (Playwright 内置)
    firefox       ->  firefox                      (需先 playwright install firefox)
    safari/webkit ->  webkit                       (需先 playwright install webkit)
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ALLURE_RESULTS = ROOT / "reports" / "allure-results"

# 友好名称 -> (pytest --browser 引擎, chromium channel)
BROWSER_MAP: dict[str, tuple[str, str]] = {
    "chrome": ("chromium", "chrome"),
    "edge": ("chromium", "msedge"),
    "chromium": ("chromium", ""),
    "firefox": ("firefox", ""),
    "safari": ("webkit", ""),
    "webkit": ("webkit", ""),
}

# 默认浏览器：想全局切换默认浏览器，只改这一处即可（下方参数与帮助文字都引用它）
DEFAULT_BROWSER = "safari"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Playwright POM 测试统一运行入口",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-b", "--browser", default=DEFAULT_BROWSER, choices=list(BROWSER_MAP),
        help=f"选择浏览器（默认 {DEFAULT_BROWSER}）",
    )
    parser.add_argument(
        "--headless", action="store_true",
        help="无头模式运行（默认显示窗口）",
    )
    parser.add_argument(
        "--slowmo", type=int, default=None,
        help="每步操作前的延迟毫秒数（调试用；CI 建议设 0）",
    )
    parser.add_argument(
        "--no-highlight", action="store_true",
        help="关闭元素高亮红框",
    )
    parser.add_argument(
        "--window", default=None, metavar="WxH",
        help="自定义窗口/视口大小，格式 宽x高，例如 1920x1080",
    )
    parser.add_argument(
        "-k", dest="keyword", default=None,
        help="按关键字筛选用例（透传给 pytest -k）",
    )
    parser.add_argument(
        "--clean", action="store_true",
        help="运行前清空历史 Allure 结果目录",
    )
    parser.add_argument(
        "--report", action="store_true",
        help="运行结束后自动用 allure serve 打开报告",
    )
    parser.add_argument(
        "paths", nargs="*", default=["tests"],
        help="要运行的测试文件/目录/用例（默认 tests）",
    )
    return parser.parse_args()


def build_env(args: argparse.Namespace) -> dict[str, str]:
    """根据命令行参数构造环境变量，供 config.settings 读取。"""
    engine, channel = BROWSER_MAP[args.browser]
    env = os.environ.copy()
    env["BROWSER_CHANNEL"] = channel
    env["HEADLESS"] = "true" if args.headless else "false"
    if args.slowmo is not None:
        env["SLOW_MO"] = str(args.slowmo)
    if args.no_highlight:
        env["HIGHLIGHT"] = "false"
    if args.window:
        try:
            width, height = args.window.lower().split("x")
            env["VIEWPORT_WIDTH"] = str(int(width))
            env["VIEWPORT_HEIGHT"] = str(int(height))
        except ValueError:
            raise SystemExit(f"--window 格式错误: {args.window!r}，应为 宽x高，例如 1920x1080")
    return env


def main() -> int:
    args = parse_args()
    engine, _ = BROWSER_MAP[args.browser]

    if args.clean and ALLURE_RESULTS.exists():
        shutil.rmtree(ALLURE_RESULTS)
        print(f"已清空历史 Allure 结果: {ALLURE_RESULTS}")

    cmd = [sys.executable, "-m", "pytest", "--browser", engine]
    if args.keyword:
        cmd += ["-k", args.keyword]
    cmd += args.paths

    print(f"运行浏览器: {args.browser} (引擎={engine})")
    print("执行命令:", " ".join(cmd))
    result = subprocess.run(cmd, cwd=ROOT, env=build_env(args))

    if args.report:
        allure = shutil.which("allure")
        if allure is None:
            print("未找到 allure 命令行工具，无法打开报告。"
                  "安装方式: brew install allure")
        else:
            print("正在启动 Allure 报告服务（Ctrl+C 退出）...")
            subprocess.run([allure, "serve", str(ALLURE_RESULTS)], cwd=ROOT)

    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
