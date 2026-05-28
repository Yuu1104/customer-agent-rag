from __future__ import annotations

import re
from collections import defaultdict

from app.schemas.route_schema import RouteResult


# Product labels must match chunk metadata in data/processed/chunks_overview.json.
PRODUCT_KEYWORDS: dict[str, list[str]] = {
    "air_conditioner": [
        "空调",
        "遥控器",
        "滤网",
        "制冷",
        "不制冷",
        "制热",
        "remote",
        "air conditioner",
        "ac",
    ],
    "camera": ["相机", "镜头", "存储卡", "电池", "拍照", "camera", "battery", "lens"],
    "drill": ["电钻", "钻头", "夹头", "充电器", "指示灯", "drill", "charger", "drill bit"],
    "generator": ["发电机", "启动", "燃油", "火花塞", "噪音", "generator", "start", "fuel", "spark plug"],
    "dishwasher": ["洗碗机", "餐具", "排水", "堵塞", "烘干", "dishwasher", "dishes"],
    "oven": ["烤箱", "预热", "温度", "oven", "preheat"],
    "water_pump": ["水泵", "不上水", "泵", "water pump"],
    "hair_dryer": ["吹风机", "风嘴", "过热", "断电", "hair dryer"],
    "vr_headset": ["vr", "头显", "画面", "模糊", "vr headset"],
    "keyboard": ["键盘", "快捷键", "keyboard"],
    "fitness_tracker": ["手环", "健身追踪器", "连接手机", "fitness tracker"],
    "exercise_bike": ["健身车", "exercise bike"],
    "ergonomic_chair": ["人体工学椅", "扶手", "椅子", "chair"],
    "refrigerator": ["冰箱", "冷藏", "温度", "refrigerator", "fridge"],
    "thermostat": ["温控器", "可编程温控器", "thermostat"],
    "mouse": ["鼠标", "蓝牙鼠标", "mouse"],
}


GENERAL_POLICY_KEYWORDS = [
    "退货",
    "退换货",
    "换货",
    "换新",
    "退款",
    "保修",
    "发票",
    "运费",
    "售后电话",
    "7天",
    "七天",
    "return",
    "refund",
    "replacement",
    "warranty",
    "invoice",
    "shipping",
]


TROUBLESHOOTING_KEYWORDS = [
    "无法",
    "不能",
    "没反应",
    "不工作",
    "故障",
    "报错",
    "问题",
    "启动不了",
    "坏了",
    "不制冷",
    "不上水",
    "闪",
    "过热",
    "模糊",
    "连接不上",
    "not working",
    "does not work",
    "won't start",
    "cannot",
    "error",
    "flashing",
    "blurry",
]


MULTI_INTENT_MARKERS = ["？", "?", "，", ",", "；", ";", "还有", "另外", "并且", "同时", "分别", "and"]


def detect_language(question: str) -> str:
    chinese_chars = re.findall(r"[\u4e00-\u9fff]", question)
    english_chars = re.findall(r"[A-Za-z]", question)

    if chinese_chars and english_chars:
        return "mixed"
    if chinese_chars:
        return "zh"
    if english_chars:
        return "en"
    return "unknown"


def _contains_policy_keyword(question: str) -> bool:
    q = question.lower()
    return any(keyword.lower() in q for keyword in GENERAL_POLICY_KEYWORDS)


def detect_product(question: str) -> tuple[str | None, float, list[str]]:
    q = question.lower()
    scores: dict[str, int] = defaultdict(int)
    matched_keywords: dict[str, list[str]] = defaultdict(list)

    for product, keywords in PRODUCT_KEYWORDS.items():
        for keyword in keywords:
            if keyword.lower() in q:
                scores[product] += 1
                matched_keywords[product].append(keyword)

    if not scores:
        return None, 0.35, []

    best_product = max(scores, key=scores.get)
    best_score = scores[best_product]
    confidence = min(0.6 + 0.15 * best_score, 0.95)
    return best_product, confidence, matched_keywords[best_product]


def detect_question_type(question: str, product: str | None) -> str:
    q = question.lower()

    if _contains_policy_keyword(question):
        return "general_policy"
    if any(keyword.lower() in q for keyword in TROUBLESHOOTING_KEYWORDS):
        return "troubleshooting"
    if product is not None:
        return "manual_qa"
    return "unclear"


def detect_need_decompose(question: str) -> bool:
    question_mark_count = question.count("？") + question.count("?")
    if question_mark_count >= 2:
        return True

    intent_words = [
        "怎么",
        "如何",
        "怎么办",
        "能不能",
        "是否",
        "多久",
        "运费",
        "退款",
        "发票",
        "售后",
        "分别",
    ]
    hit_count = sum(1 for word in intent_words if word in question)
    if hit_count >= 2:
        return True

    lower = question.lower()
    if " and " in lower and (question_mark_count >= 1 or _contains_policy_keyword(question)):
        return True

    if any(marker in question for marker in MULTI_INTENT_MARKERS) and hit_count >= 2:
        return True

    return False


def route_question(question: str) -> RouteResult:
    language = detect_language(question)
    product, product_conf, matched_keywords = detect_product(question)
    question_type = detect_question_type(question, product)
    need_decompose = detect_need_decompose(question)

    if question_type == "general_policy":
        need_rag = False
    else:
        need_rag = product is not None

    confidence = product_conf
    if question_type == "unclear":
        confidence = min(confidence, 0.45)
    if question_type == "general_policy" and product is None:
        confidence = max(confidence, 0.75)

    reason_parts = [f"language={language}"]
    if product:
        reason_parts.append(f"product={product}, matched={matched_keywords}")
    else:
        reason_parts.append("未识别到明确产品")
    reason_parts.append(f"question_type={question_type}")

    return RouteResult(
        language=language,
        product=product,
        question_type=question_type,
        need_rag=need_rag,
        need_decompose=need_decompose,
        confidence=round(confidence, 2),
        reason="；".join(reason_parts),
    )
