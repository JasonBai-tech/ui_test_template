# 测试运行报错排查记录

> 记录日期：2026-07-21
> 涉及用例：`tests/android/test_index.py::TestAndroidIndex::test_browser_index`

## 报错现象

运行 `pytest tests/android/test_index.py -m android` 报错，测试未进入用例本体就失败了（ERROR 而非 FAILED）。

## 根因分析（共两层）

### 第一层：Appium Server 未启动（Connection refused）

**报错信息：**

```
urllib3.exceptions.MaxRetryError: HTTPConnectionPool(host='127.0.0.1', port=4723):
Max retries exceeded with url: /session
(Caused by NewConnectionError(... [Errno 61] Connection refused))
```

**原因：**

conftest.py 的 `driver` fixture 调用 `create_driver()` 时，会向 `http://127.0.0.1:4723/session` 发起 HTTP 请求创建会话。如果 Appium server 没有在 4723 端口上运行，就会报「连接被拒绝」。

之前手动启动的 Appium server（pid 5735）已退出（后台进程超时/终端关闭导致），端口没人监听。

**解决方法：**

在跑测试前确保 Appium server 已启动：

```bash
export ANDROID_HOME=/Users/laobai/Library/Android/sdk
export ANDROID_SDK_ROOT="$ANDROID_HOME"
export PATH="$ANDROID_HOME/platform-tools:$PATH"

# 启动（后台运行）
nohup appium server -p 4723 > /tmp/appium_server.log 2>&1 &

# 验证端口就绪
lsof -i :4723 | grep LISTEN
```

> 建议把 `ANDROID_HOME` 写入 `~/.zshrc`，省得每次手动 export。

---

### 第二层：频道 Tab 元素找不到（NoSuchElementError）

启动 server 后重跑，会话创建成功，但用例执行到中间失败：

**报错信息：**

```
selenium.common.exceptions.TimeoutException:
NoSuchElementError: An element could not be located on the page using the given search parameters.
```

**执行日志：**

```
click ('accessibility id', '推荐')   ✅
click ('accessibility id', '热榜')   ✅
click ('accessibility id', '广州')   ❌ 找不到
```

**原因：**

`browser_index()` 方法连续点击 5 个频道 Tab（推荐→热榜→广州→小说→发现）。问题在于：

1. **Tab 横向滚动**：今日头条顶部频道栏是 HorizontalScrollView，屏幕一次只显示部分 Tab。切到「热榜」后，「广州」可能已滚出可视区域，UiAutomator2 找不到不可见的控件。
2. **「广州」是位置频道**：基于 GPS 定位动态生成的本地频道，在不同设备/账号上不一定存在，定位不稳定。
3. **切换页面影响控件树**：每次点击一个 Tab 都会触发页面加载，频道栏的控件树可能短暂重建，导致连续快速点击时定位失败。

**解决建议：**

| 方案 | 说明 |
|------|------|
| 只点固定频道 | 只使用「推荐」「视频」「热榜」等所有设备通用的 Tab，避免「广州」这类位置频道 |
| 先滚动后点击 | 对不在可视区的 Tab，先横向滑动 Tab 栏使其可见，再点击 |
| 存在性判断 | 点击前用 `find_all` 检查元素是否存在，不存在则跳过 |
| 减少连点 | 一个 Tab 一个用例，每次回到首页再切，避免页面切换的竞态 |

---

## 最终结论

| 层 | 根因 | 严重度 | 状态 |
|----|------|--------|------|
| 环境层 | Appium server 没启动，4723 端口无人监听 | 致命 | ✅ 启动 server 后解决 |
| 用例层 | browser_index 连续点击不稳定 Tab，切换后定位失败 | 中等 | ⚠️ 需优化 Page Object 和测试逻辑 |

## 附：快速验证环境的命令

```bash
# 1. 检查设备
adb devices

# 2. 检查 Appium server
lsof -i :4723 | grep LISTEN

# 3. 检查前台 App
adb shell dumpsys window | grep mCurrentFocus

# 如果 server 没起，一行启动：
bash -c 'export ANDROID_HOME=/Users/laobai/Library/Android/sdk && nohup appium server -p 4723 > /tmp/appium_server.log 2>&1 &'
```
