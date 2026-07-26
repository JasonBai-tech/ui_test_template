#!/usr/bin/env bash
#
# 项目统一运行入口（Cucumber-JVM + Selenium 版），对应 Python 版的 run.py。
#
# 把「选浏览器 / 有头无头 / 慢放 / 筛选场景 / 出 Allure 报告」这些常用操作
# 封装成一个脚本，底层调用 mvn test 并通过 -D 传参。
#
# ------------------------------------------------------------------------
# 用法示例：
#   ./run.sh                          # 默认 Chrome，跑全部场景
#   ./run.sh -b edge                  # 用 Microsoft Edge
#   ./run.sh -b firefox               # 用 Firefox
#   ./run.sh -b safari                # 用 Safari
#   ./run.sh --headless               # 无头模式（Safari 不支持，会被忽略）
#   ./run.sh --slowmo 0               # 全速跑（每步不加延迟）
#   ./run.sh --no-highlight           # 关闭元素高亮红框
#   ./run.sh --window 1920x1080       # 自定义窗口大小
#   ./run.sh -k 登录                   # 按场景名关键字筛选（cucumber.filter.name）
#   ./run.sh -t @cart                 # 按标签筛选（cucumber.filter.tags）
#   ./run.sh -f src/test/resources/features/cart.feature  # 指定 .feature
#   ./run.sh --clean                  # 先清空历史 Allure 结果再跑
#   ./run.sh --report                 # 跑完自动用 allure serve 打开报告
# ------------------------------------------------------------------------
# 首次用 Safari 需先执行一次：safaridriver --enable

set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ALLURE_RESULTS="$ROOT/reports/allure-results"

BROWSER="chrome"
HEADLESS="false"
SLOWMO=""
HIGHLIGHT=""
WINDOW=""
KEYWORD=""
TAGS=""
FEATURE=""
CLEAN="false"
REPORT="false"

while [[ $# -gt 0 ]]; do
  case "$1" in
    -b|--browser)   BROWSER="$2"; shift 2 ;;
    --headless)     HEADLESS="true"; shift ;;
    --slowmo)       SLOWMO="$2"; shift 2 ;;
    --no-highlight) HIGHLIGHT="false"; shift ;;
    --window)       WINDOW="$2"; shift 2 ;;
    -k|--name)      KEYWORD="$2"; shift 2 ;;
    -t|--tags)      TAGS="$2"; shift 2 ;;
    -f|--feature)   FEATURE="$2"; shift 2 ;;
    --clean)        CLEAN="true"; shift ;;
    --report)       REPORT="true"; shift ;;
    *) echo "未知参数: $1"; exit 1 ;;
  esac
done

# 组装 mvn -D 系统属性（Settings.java 会读取这些）
ARGS=(test -q)
# 若存在项目本地 Maven 配置（只用 Aliyun 镜像），优先使用它，避免全局 settings 里不可达的内网仓库
[[ -f "$ROOT/.mvn-settings.xml" ]] && ARGS+=("-s" "$ROOT/.mvn-settings.xml")
ARGS+=("-DBROWSER=$BROWSER")
ARGS+=("-DHEADLESS=$HEADLESS")
[[ -n "$SLOWMO" ]]    && ARGS+=("-DSLOW_MO=$SLOWMO")
[[ -n "$HIGHLIGHT" ]] && ARGS+=("-DHIGHLIGHT=$HIGHLIGHT")
if [[ -n "$WINDOW" ]]; then
  WIDTH="${WINDOW%x*}"; HEIGHT="${WINDOW#*x}"
  ARGS+=("-DVIEWPORT_WIDTH=$WIDTH" "-DVIEWPORT_HEIGHT=$HEIGHT")
fi
[[ -n "$KEYWORD" ]] && ARGS+=("-Dcucumber.filter.name=$KEYWORD")
[[ -n "$TAGS" ]]    && ARGS+=("-Dcucumber.filter.tags=$TAGS")
[[ -n "$FEATURE" ]] && ARGS+=("-Dcucumber.features=$FEATURE")

if [[ "$CLEAN" == "true" && -d "$ALLURE_RESULTS" ]]; then
  rm -rf "$ALLURE_RESULTS"
  echo "已清空历史 Allure 结果: $ALLURE_RESULTS"
fi

echo "运行浏览器: $BROWSER"
echo "执行命令: mvn ${ARGS[*]}"
( cd "$ROOT" && mvn "${ARGS[@]}" )

if [[ "$REPORT" == "true" ]]; then
  if command -v allure >/dev/null 2>&1; then
    echo "正在启动 Allure 报告服务（Ctrl+C 退出）..."
    ( cd "$ROOT" && allure serve "$ALLURE_RESULTS" )
  else
    echo "未找到 allure 命令行工具，无法打开报告。安装方式: brew install allure"
    echo "也可用: mvn allure:serve"
  fi
fi
