"""图像匹配封装：模板匹配 + 特征点匹配。

============================================================================
重要声明（算法来源）
============================================================================
本模块**不自己实现**任何图像匹配算法。下面用到的模板匹配、特征点匹配
（SIFT / KAZE / BRISK / AKAZE / ORB / BRIEF / SURF）的全部算法实现，
均**直接复用自 Airtest 开源项目**的 `airtest.aircv` 模块：

    - 模板匹配：  airtest.aircv.template_matching.TemplateMatching
    - 特征点匹配：airtest.aircv.keypoint_matching.{KAZE,BRISK,AKAZE,ORB}Matching
                 airtest.aircv.keypoint_matching_contrib.{SIFT,SURF,BRIEF}Matching

Airtest 项目地址：https://github.com/AirtestProject/Airtest
许可证：Apache License 2.0（版权归 Airtest / 网易 所有）。
换句话说：**这一段图像匹配能力是"抄"（复用）Airtest 的**，本文件只是把它
封装成对 Appium 截图友好的调用方式，方便在本框架里用。

============================================================================
概念说明
============================================================================
- im_source：大图，即被搜索的整屏截图（driver 截的屏）。
- im_search：小图，即要在大图里找的目标模板（提前裁好的按钮/图标 png）。
- 两者都是 OpenCV 的 BGR ndarray（numpy 数组）。
- find_best_result() 返回：
      {"result": (x, y), "rectangle": (...), "confidence": float}
  找不到则返回 None。其中 (x, y) 是"目标中心点"在大图里的像素坐标。
"""
from __future__ import annotations

from typing import Optional

import cv2
import numpy as np

# ↓↓↓ 全部算法来自 Airtest 开源仓库（airtest.aircv），此处仅 import 复用 ↓↓↓
from airtest.aircv.template_matching import TemplateMatching
from airtest.aircv.keypoint_matching import (
    AKAZEMatching,
    BRISKMatching,
    KAZEMatching,
    ORBMatching,
)
from airtest.aircv.keypoint_matching_contrib import (
    BRIEFMatching,
    SIFTMatching,
    SURFMatching,
)
# ↑↑↑ 以上算法类均为 Airtest 的实现（Apache-2.0） ↑↑↑

from utils.logger import get_logger

logger = get_logger("image")

# 特征点匹配算法名 -> Airtest 对应实现类（全部来自 airtest.aircv）
FEATURE_MATCHERS = {
    "sift": SIFTMatching,
    "surf": SURFMatching,
    "brief": BRIEFMatching,
    "kaze": KAZEMatching,
    "brisk": BRISKMatching,
    "akaze": AKAZEMatching,
    "orb": ORBMatching,
}


def imread(path: str) -> np.ndarray:
    """读取图片为 OpenCV BGR ndarray（支持中文路径）。

    输入
        path (str): 图片文件路径，如 "data/images/login_btn.png"。
    输出
        -> np.ndarray: BGR 图像数组。
    异常
        FileNotFoundError: 文件不存在或无法解码时抛出。
    """
    data = np.fromfile(path, dtype=np.uint8)   # np.fromfile 兼容中文路径
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(f"无法读取图片: {path}")
    return img


def match_template(im_source: np.ndarray, im_search: np.ndarray,
                   threshold: float = 0.8, rgb: bool = True) -> Optional[dict]:
    """模板匹配（像素级相似，速度快，要求分辨率/缩放一致）。

    算法实现来自 Airtest 的 TemplateMatching（Apache-2.0），本函数仅做转调。

    输入
        im_source (ndarray): 大图=整屏截图。
        im_search (ndarray): 小图=要找的模板。
        threshold (float)  : 置信度阈值 0~1，默认 0.8，低于则视为没找到。
        rgb (bool)         : 是否按彩色通道计算置信度，默认 True。
    输出
        -> dict | None: 命中返回 {"result": (x, y), "rectangle", "confidence"}，
                        否则 None。
    """
    result = TemplateMatching(im_search, im_source, threshold=threshold, rgb=rgb).find_best_result()
    logger.info("match_template -> %s", result)
    return result


def match_feature(im_source: np.ndarray, im_search: np.ndarray,
                  method: str = "sift", threshold: float = 0.8,
                  rgb: bool = True) -> Optional[dict]:
    """特征点匹配（抗缩放/旋转，适合不同分辨率，速度略慢）。

    算法实现来自 Airtest 的关键点匹配类（SIFT/KAZE/... Apache-2.0），本函数仅转调。

    输入
        im_source (ndarray): 大图=整屏截图。
        im_search (ndarray): 小图=要找的模板。
        method (str)       : 特征算法名，见 FEATURE_MATCHERS，默认 "sift"。
        threshold (float)  : 置信度阈值 0~1，默认 0.8。
        rgb (bool)         : 是否按彩色通道计算置信度，默认 True。
    输出
        -> dict | None: 命中返回 {"result": (x, y), ...}，否则 None。
    异常
        ValueError: method 不在支持列表中时抛出。
    """
    matcher_cls = FEATURE_MATCHERS.get(method.lower())
    if matcher_cls is None:
        raise ValueError(f"不支持的特征匹配算法 '{method}'，可选: {list(FEATURE_MATCHERS)}")
    result = matcher_cls(im_search, im_source, threshold=threshold, rgb=rgb).find_best_result()
    logger.info("match_feature[%s] -> %s", method, result)
    return result
