"""简单的日志封装，统一测试输出格式。

同时输出到两个地方：
    1) 控制台（StreamHandler）——运行时实时查看。
    2) 日志文件（FileHandler）——保存到项目根目录的 logs/ 下，
       按天分文件，形如 logs/test_20260720.log，便于事后排查。
"""
import logging
from datetime import datetime
from pathlib import Path

# logs/ 目录固定在项目根目录下（utils 的上一级）
LOG_DIR = Path(__file__).resolve().parent.parent / "logs"

_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"
_DATEFMT = "%Y-%m-%d %H:%M:%S"


def get_logger(name: str = "cucumber-selenium") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:  # 避免重复添加 handler
        LOG_DIR.mkdir(parents=True, exist_ok=True)  # 目录不存在则自动创建
        formatter = logging.Formatter(_FORMAT, datefmt=_DATEFMT)

        # 控制台输出
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)

        # 文件输出（按天分文件）
        log_file = LOG_DIR / f"test_{datetime.now():%Y%m%d}.log"
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        logger.setLevel(logging.INFO)
    return logger
