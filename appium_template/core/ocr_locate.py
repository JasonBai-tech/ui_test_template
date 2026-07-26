"""OCR 文字定位封装：截图 -> 识别文字 -> 按关键词定位坐标。

============================================================================
重要声明（算法/模型来源）
============================================================================
本模块**不自己实现**任何 OCR 算法与模型。文字检测 + 文字识别的全部算法与
预训练模型，均**直接复用自 RapidOCR 开源项目**（PaddleOCR 的 ONNX 移植版）：

    - 开源库： rapidocr-onnxruntime  ->  https://github.com/RapidAI/RapidOCR
    - 底层模型来自 PaddleOCR ->  https://github.com/PaddlePaddle/PaddleOCR
    - 许可证： Apache License 2.0

换句话说：**这一段 OCR 能力是"抄"（复用）RapidOCR / PaddleOCR 的**，
本文件只是把它封装成对 Appium 截图友好的调用方式（识别 + 关键词查找）。
思路与 core/image_match.py（复用 Airtest 的图像匹配）完全一致。

============================================================================
概念说明
============================================================================
- 输入 img：OpenCV 的 BGR ndarray（一般是 driver 截的整屏）。
- RapidOCR 引擎调用返回 [[box, text, score], ...]：
      box  ：文字框 4 个角点 [[x,y],[x,y],[x,y],[x,y]]（截图像素坐标）。
      text ：识别出的字符串。
      score：置信度 0~1。
- 本模块把它整理成统一的 dict：{"box","text","score","center":(x,y)}。
"""
from __future__ import annotations

from typing import List, Optional, Tuple

import numpy as np

from utils.logger import get_logger

logger = get_logger("ocr")

# RapidOCR 引擎单例：首次调用时才加载模型（较慢，之后复用）。
_engine = None


def get_engine():
    """获取（惰性创建）RapidOCR 引擎单例。

    输出
        -> RapidOCR: 引擎对象。首次调用会加载模型，耗时略久。
    """
    global _engine
    if _engine is None:
        # 算法与模型来自 RapidOCR 开源项目（Apache-2.0）
        from rapidocr_onnxruntime import RapidOCR
        logger.info("loading RapidOCR engine ...")
        _engine = RapidOCR()
    return _engine


def _center(box) -> Tuple[int, int]:
    """内部方法：由文字框 4 角点求中心坐标 (x, y)（截图像素坐标）。"""
    pts = np.array(box, dtype=float)
    return int(pts[:, 0].mean()), int(pts[:, 1].mean())


def ocr_recognize(img: np.ndarray) -> List[dict]:
    """对整张图做 OCR，返回识别到的所有文字块。

    识别算法/模型来自 RapidOCR（Apache-2.0），本函数仅做转调与结果整理。

    输入
        img (ndarray): BGR 图像（一般是整屏截图）。
    输出
        -> List[dict]: 每个元素为
           {"box": 4角点, "text": str, "score": float, "center": (x, y)}；
           没识别到文字返回 []。
    """
    result, _ = get_engine()(img)
    blocks: List[dict] = []
    for box, text, score in (result or []):
        blocks.append({"box": box, "text": text,
                       "score": float(score), "center": _center(box)})
    logger.info("ocr_recognize -> %d block(s)", len(blocks))
    return blocks


def find_text(img: np.ndarray, keyword: str, match: str = "contains",
              ignore_case: bool = True,
              min_score: float = 0.5) -> Optional[Tuple[int, int]]:
    """在图里找包含/等于关键词的文字，返回其中心的截图像素坐标。

    输入
        img (ndarray)     : BGR 整屏截图。
        keyword (str)     : 要找的文字，如 "登录" / "Login"。
        match (str)       : "contains"(默认,子串包含) 或 "exact"(完全相等)。
        ignore_case (bool): 是否忽略大小写，默认 True。
        min_score (float) : 识别置信度下限，低于此值的文字块忽略，默认 0.5。
    输出
        -> Tuple[int, int] | None: 命中返回该文字中心的像素坐标 (x, y)，否则 None。
    """
    kw = keyword.lower() if ignore_case else keyword
    for blk in ocr_recognize(img):
        if blk["score"] < min_score:
            continue
        text = blk["text"].lower() if ignore_case else blk["text"]
        hit = (text == kw) if match == "exact" else (kw in text)
        if hit:
            logger.info("find_text hit %r -> %s", keyword, blk["center"])
            return blk["center"]
    return None
