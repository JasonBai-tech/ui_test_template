package com.saucedemo.utils;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * 简单的日志封装，统一测试输出格式（对应 Python 版 utils/logger.py）。
 *
 * <p>底层使用 SLF4J + Logback。输出到两个地方（见 src/main/resources/logback.xml）：</p>
 * <ol>
 *   <li>控制台 —— 运行时实时查看；</li>
 *   <li>日志文件 —— 保存到项目根目录 logs/ 下，按天分文件，形如 logs/test_20260720.log。</li>
 * </ol>
 */
public final class LogUtil {

    private LogUtil() {
    }

    private static final Logger LOG = LoggerFactory.getLogger("cucumber-selenium");

    /** 获取全局共享的 logger。 */
    public static Logger get() {
        return LOG;
    }

    public static void info(String message) {
        LOG.info(message);
    }
}
