#!/usr/bin/env python
"""项目统一运行入口（Cucumber/Behave + Selenium 版）。

把「选浏览器 / 有头无头 / 慢放 / 筛选场景 / 出 Allure 报告」这些常用操作
封装成一个脚本，避免每次都记一长串 behave 命令。

------------------------------------------------------------------------
用法示例：
    python run.py                       # 默认 Chrome，跑全部场景
    python run.py -b edge               # 用 Microsoft Edge
    python run.py -b firefox            # 用 Firefox
    python run.py -b safari             # 用 Safari
    python run.py --headless            # 无头模式（Safari 不支持，会被忽略）
    python run.py --slowmo 0            # 全速跑（每步不加延迟）
    python run.py --no-highlight        # 关闭元素高亮红框
    python run.py --window 1920x1080    # 自定义窗口大小
    python run.py -k 登录                # 按场景名关键字筛选（behave --name）
    python run.py -t @cart              # 按标签筛选（behave --tags）
    python run.py features/cart.feature # 指定 .feature 文件/目录
    python run.py -b firefox --report   # 跑完自动打开 Allure 报告
    python run.py --clean               # 先清空历史 Allure 结果再跑
------------------------------------------------------------------------

与 pytest 版的区别：
    这里驱动的是 behave（Python 版 Cucumber）。浏览器由环境变量 BROWSER 决定
    （run.py 会把 -b 的值写入 BROWSER，config/settings.py 读取它）。
    Allure 输出格式已在 behave.ini 里配置好，无需在命令行重复指定。
    首次用 Safari 需先执行一次：safaridriver --enable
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

# 支持的浏览器（Selenium 原生引擎名）
BROWSERS = ["chrome", "edge", "firefox", "safari"]

# 默认浏览器：想全局切换默认浏览器，只改这一处即可（下方参数与帮助文字都引用它）
DEFAULT_BROWSER = "chrome"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Cucumber(Behave) + Selenium 测试统一运行入口",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-b", "--browser", default=DEFAULT_BROWSER, choices=BROWSERS,
        help=f"选择浏览器（默认 {DEFAULT_BROWSER}）",
    )
    parser.add_argument(
        "--headless", action="store_true",
        help="无头模式运行（Safari 不支持，会被忽略）",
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
        help="自定义窗口大小，格式 宽x高，例如 1920x1080",
    )
    parser.add_argument(
        "-k", dest="keyword", default=None,
        help="按场景名关键字筛选（透传给 behave --name）",
    )
    parser.add_argument(
        "-t", "--tags", default=None,
        help="按标签筛选（透传给 behave --tags，例如 @cart 或 ~@demo）",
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
        "paths", nargs="*", default=[],
        help="要运行的 .feature 文件/目录（默认由 behave.ini 的 paths 决定：features）",
    )
    return parser.parse_args()


def build_env(args: argparse.Namespace) -> dict[str, str]:
    """根据命令行参数构造环境变量，供 config.settings 读取。"""
    env = os.environ.copy()
    env["BROWSER"] = args.browser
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

    if args.clean and ALLURE_RESULTS.exists():
        shutil.rmtree(ALLURE_RESULTS)
        print(f"已清空历史 Allure 结果: {ALLURE_RESULTS}")

    cmd = [sys.executable, "-m", "behave"]
    if args.keyword:
        cmd += ["--name", args.keyword]
    if args.tags:
        cmd += ["--tags", args.tags]
    cmd += args.paths  # 为空则用 behave.ini 里的 paths=features

    print(f"运行浏览器: {args.browser}")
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
