import hashlib
import re
from typing import Any


# 精确文件名映射：适合已知、固定的数据集
MANUAL_PRODUCT_MAP = {
    "VR头显手册.txt": "vr_headset",
    "人体工学椅手册.txt": "ergonomic_chair",
    "健身单车手册.txt": "exercise_bike",
    "健身追踪器手册.txt": "fitness_tracker",
    "冰箱手册.txt": "refrigerator",
    "键盘手册.txt": "keyboard",
    "发电机手册.txt": "generator",
    "温控器手册.txt": "thermostat",
    "吹风机手册.txt": "hair_dryer",
    "水泵手册.txt": "water_pump",
    "洗碗机手册.txt": "dishwasher",
    "烤箱手册.txt": "oven",
    "电钻手册.txt": "drill",
    "相机手册.txt": "camera",
    "空气净化器手册.txt": "air_purifier",
    "空调手册.txt": "air_conditioner",
    "鼠标手册.txt": "mouse",

    # 之前 unknown 的单产品手册
    "摩托艇手册.txt": "jet_ski",
    "儿童电动摩托车手册.txt": "kids_electric_motorcycle",
    "蒸汽清洁机手册.txt": "steam_cleaner",
}


# 关键词映射：作为兜底规则，尤其用于“汇总英文手册.txt”的 chunk 级识别
PRODUCT_KEYWORDS = {
    "vr_headset": ["VR", "头显", "vr headset", "ps vr", "virtual reality headset"],
    "air_conditioner": ["空调", "air conditioner", "air conditioning"],
    "drill": ["电钻", "power drill", "cordless drill", "electric drill", "drill"],
    "generator": ["发电机", "generator", "portable generator"],
    "camera": ["相机", "camera", "digital camera"],
    "dishwasher": ["洗碗机", "dishwasher"],
    "oven": ["烤箱", "oven", "electric oven"],
    "water_pump": ["水泵", "water pump"],
    "hair_dryer": ["吹风机", "hair dryer", "blow dryer"],
    "air_purifier": ["空气净化器", "air purifier"],
    "keyboard": ["键盘", "keyboard", "mechanical keyboard", "programmable keyboard"],
    "fitness_tracker": ["健身追踪器", "手环", "fitness tracker", "activity tracker", "smart band"],
    "exercise_bike": ["健身单车", "exercise bike", "stationary bike"],
    "ergonomic_chair": ["人体工学椅", "ergonomic chair", "office chair"],
    "refrigerator": ["冰箱", "refrigerator", "fridge"],
    "thermostat": ["温控器", "thermostat", "programmable thermostat"],
    "mouse": ["鼠标", "bluetooth mouse", "laser mouse", "wireless mouse"],

    # 新增产品
    "jet_ski": ["摩托艇", "jet ski", "personal watercraft"],
    "kids_electric_motorcycle": [
        "儿童电动摩托车",
        "kids electric motorcycle",
        "children electric motorcycle",
        "ride-on motorcycle",
    ],
    "steam_cleaner": ["蒸汽清洁机", "steam cleaner", "steam mop"],
}


DOCUMENT_TITLE_KEYWORDS = {
    "使用说明书",
    "说明书",
    "用户手册",
    "操作手册",
    "user manual",
    "instruction manual",
    "manual",
}


def detect_product_from_file(file_name: str) -> str:
    """
    根据文件名识别产品类别。
    优先精确映射，失败后再用关键词兜底。
    """
    if file_name in MANUAL_PRODUCT_MAP:
        return MANUAL_PRODUCT_MAP[file_name]

    file_name_lower = file_name.lower()
    for product, keywords in PRODUCT_KEYWORDS.items():
        if any(keyword.lower() in file_name_lower for keyword in keywords):
            return product

    return "unknown"


def detect_product_from_text(text: str) -> str:
    """
    根据文本内容识别产品类别。
    主要用于“汇总英文手册.txt”这类多产品合并文件。
    """
    text_lower = text.lower()

    for product, keywords in PRODUCT_KEYWORDS.items():
        for keyword in keywords:
            if keyword.lower() in text_lower:
                return product

    return "unknown"


def detect_language(text: str) -> str:
    """
    简单语言识别：
    含中文字符则标记为 zh，否则标记为 en。
    """
    return "zh" if re.search(r"[\u4e00-\u9fff]", text) else "en"


def make_chunk_id(product: str, source_file: str, chunk_index: int) -> str:
    """
    生成稳定 chunk_id。
    格式：product + 文件哈希 + chunk 顺序号
    """
    base = f"{product}:{source_file}"
    digest = hashlib.md5(base.encode("utf-8")).hexdigest()[:8]
    return f"{product}_{digest}_{chunk_index:06d}"


def normalize_section_title(line: str) -> str:
    """
    标题规范化：
    1. 去掉 Markdown 的 #
    2. 把过长标题压短
    3. 尽量避免把正文混进 section_title
    """
    title = line.strip().lstrip("#").strip()

    # 常见中文标题词：如果标题以这些词开头，优先保留标题词本身
    common_titles = [
        "警告",
        "注意",
        "安全",
        "目录",
        "安装",
        "使用",
        "操作",
        "维护",
        "清洁",
        "故障",
        "规格",
        "保修",
        "能效说明",
        "致英国用户",
    ]

    for key in common_titles:
        if title.startswith(key):
            # 例如 “警告 使用本产品前……” 规范为 “警告”
            if len(title) > len(key):
                return key
            return title

    # 如果标题里混入正文，按常见标点截断
    for sep in ["。", "；", ";", "：", ":", "，", ","]:
        if sep in title:
            title = title.split(sep)[0].strip()
            break

    if len(title) > 40:
        title = title[:40].strip()

    return title or "未命名章节"


def is_document_title(title: str) -> bool:
    """
    判断是否是文档级标题，例如“使用说明书”“User Manual”。
    这类标题通常不应该单独生成 chunk，而应作为上级 metadata。
    """
    t = title.strip().lower()
    return t in DOCUMENT_TITLE_KEYWORDS


def is_heading_line(line: str) -> bool:
    """
    识别标题行。
    注意：识别为标题，不代表一定生成 chunk。
    标题只作为 metadata，正文才进入 text。
    """
    line = line.strip()

    if not line:
        return False

    # 排除项目符号，避免把 bullet 当标题
    if line.startswith(("●", "-", "•", "*")):
        return False

    if line.startswith("#"):
        return True

    if re.match(r"^第[一二三四五六七八九十0-9]+[章节部分]", line):
        return True

    # 1. 安装步骤 / 1.1 注意事项 / 2、使用方法
    if re.match(r"^[0-9]+(\.[0-9]+)*[、.．\s]+\S+", line):
        return True

    # 较短、无明显句末标点的行，可能是标题
    if len(line) <= 30 and not line.endswith(("。", "；", ";", ",", "，", ".")):
        return True

    return False


def is_semantic_boundary(paragraph: str) -> bool:
    """
    判断一个段落是否像新的语义边界。
    如果是新的步骤、故障点或小节，不应强行和前一个 buffer 合并。
    """
    p = paragraph.strip()

    if not p:
        return False

    # 编号项：1. xxx / 1、xxx / （1）xxx
    if re.match(r"^(\d+[\.\、．]|\（\d+\）|\(\d+\))\s*\S+", p):
        return True

    boundary_keywords = [
        "安装",
        "使用",
        "连接",
        "充电",
        "清洁",
        "维护",
        "故障",
        "排除",
        "警告",
        "注意",
        "规格",
        "保修",
        "解决方法",
        "步骤",
        "Warning",
        "Caution",
        "Troubleshooting",
        "Maintenance",
        "Installation",
    ]

    if len(p) <= 60 and any(k.lower() in p.lower() for k in boundary_keywords):
        return True

    return False


def split_into_sections(text: str) -> list[dict[str, Any]]:
    """
    按标题划分 section。

    核心原则：
    1. 标题是 metadata，不进入正文 text。
    2. 没有正文的标题不生成 section。
    3. 连续标题中，文档级标题作为 manual_title，后续标题作为 section_title。
    """
    sections: list[dict[str, Any]] = []

    manual_title = ""
    current_title = "未命名章节"
    current_path: list[str] = []
    current_lines: list[str] = []
    pending_titles: list[str] = []

    def flush_current_section() -> None:
        nonlocal current_lines, manual_title

        section_text = "\n".join(current_lines).strip()
        if not section_text:
            current_lines = []
            return

        path = current_path[:] if current_path else [current_title]

        # 如果第一个标题是“使用说明书 / User Manual”，作为 manual_title
        if path and is_document_title(path[0]):
            if not manual_title:
                manual_title = path[0]
            path = path[1:]

        section_title = path[-1] if path else current_title

        sections.append({
            "manual_title": manual_title,
            "section_title": section_title,
            "section_path": path,
            "text": section_text,
        })

        current_lines = []

    for raw_line in text.split("\n"):
        line = raw_line.strip()

        if not line:
            current_lines.append("")
            continue

        if is_heading_line(line):
            title = normalize_section_title(line)

            # 如果标题出现前已经积累了正文，先保存上一个 section
            if "\n".join(current_lines).strip():
                flush_current_section()
                pending_titles = []

            # 标题只更新 metadata 上下文，不进入正文
            pending_titles.append(title)

            # 连续标题场景下，保留标题路径
            current_path = pending_titles[:]
            current_title = title

        else:
            current_lines.append(line)

    # 文件末尾保存最后一个 section
    if "\n".join(current_lines).strip():
        flush_current_section()

    return [s for s in sections if s["text"].strip()]


def split_long_text(text: str, max_chars: int = 800, overlap: int = 80) -> list[str]:
    """
    长文本兜底切分。
    优先尝试在句号、分号、换行等位置切，避免直接把句子切断。
    """
    text = text.strip()
    if len(text) <= max_chars:
        return [text]

    chunks = []
    start = 0

    while start < len(text):
        hard_end = min(start + max_chars, len(text))

        if hard_end == len(text):
            chunk = text[start:hard_end].strip()
            if chunk:
                chunks.append(chunk)
            break

        window = text[start:hard_end]

        # 尽量找靠后的自然断点
        cut_pos = -1
        for sep in ["。\n", "；\n", ".\n", "\n", "。", "；", ";", "."]:
            pos = window.rfind(sep)
            if pos > int(max_chars * 0.55):
                cut_pos = pos + len(sep)
                break

        if cut_pos == -1:
            cut_pos = len(window)

        end = start + cut_pos
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        # overlap 防止边界信息丢失
        start = max(0, end - overlap)

        if start >= end:
            start = end

    return chunks


def split_section_to_chunks(
    section_text: str,
    max_chars: int = 800,
    min_chars: int = 120,
) -> list[str]:
    """
    section 内部切分：
    1. 先按空行切段落
    2. 段落合并时考虑长度和语义边界
    3. 过长时使用 split_long_text 兜底
    4. 短 chunk 尽量向前合并
    """
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", section_text) if p.strip()]

    chunks: list[str] = []
    buffer = ""

    for para in paragraphs:
        if not buffer:
            buffer = para
            continue

        can_merge_by_length = len(buffer) + len(para) + 2 <= max_chars
        is_new_boundary = is_semantic_boundary(para)

        if can_merge_by_length and not is_new_boundary:
            buffer = buffer + "\n\n" + para
        else:
            chunks.extend(split_long_text(buffer, max_chars=max_chars))
            buffer = para

    if buffer:
        chunks.extend(split_long_text(buffer, max_chars=max_chars))

    # 合并过短 chunk，避免上下文不足
    merged: list[str] = []
    for chunk in chunks:
        chunk = chunk.strip()
        if not chunk:
            continue

        if merged and len(chunk) < min_chars and "<PIC>" not in chunk:
            merged[-1] = merged[-1] + "\n" + chunk
        else:
            merged.append(chunk)

    return merged


def split_manual_to_chunks(manual: dict[str, Any], max_chars: int = 800) -> list[dict[str, Any]]:
    """
    把单个手册记录切成带 metadata 的 chunks。

    对普通单产品手册：
    - 使用文件级 product。

    对“汇总英文手册.txt”：
    - 优先根据当前 section/chunk 识别 product；
    - 如果当前 chunk 没有产品关键词，则继承最近一次识别出的 active_product。
    """
    source_file = manual["file_name"]
    file_path = manual.get("file_path", "")
    text = manual["text"]

    file_product = detect_product_from_file(source_file)
    language = detect_language(text)
    manual_name = source_file.rsplit(".", 1)[0]

    sections = split_into_sections(text)

    all_chunks: list[dict[str, Any]] = []
    chunk_index = 1

    # 用于汇总英文手册的产品上下文继承
    active_product = file_product

    for section in sections:
        manual_title = section.get("manual_title", "")
        section_title = section["section_title"]
        section_path = section.get("section_path", [])
        section_chunks = split_section_to_chunks(section["text"], max_chars=max_chars)

        # 先用 section 级上下文识别一次
        section_context = "\n".join([
            manual_title,
            section_title,
            " / ".join(section_path),
        ])

        section_product = detect_product_from_text(section_context)

        if source_file == "汇总英文手册.txt" and section_product != "unknown":
            active_product = section_product

        for chunk_text in section_chunks:
            chunk_text = chunk_text.strip()

            # 最终过滤无检索价值的短 chunk
            # 注意：有 <PIC> 的短 chunk 暂时保留，为后续图片映射预留
            if len(chunk_text) < 30 and "<PIC>" not in chunk_text:
                continue

            has_pic = "<PIC>" in chunk_text

            # 普通手册默认使用文件级 product
            chunk_product = file_product

            if source_file == "汇总英文手册.txt":
                # 汇总英文手册：先看当前 chunk 是否能识别产品
                chunk_context = "\n".join([
                    manual_title,
                    section_title,
                    " / ".join(section_path),
                    chunk_text,
                ])
                detected = detect_product_from_text(chunk_context)

                if detected != "unknown":
                    chunk_product = detected
                    active_product = detected
                else:
                    # 当前 chunk 无产品关键词时，继承最近一次识别出的产品
                    chunk_product = active_product

            elif chunk_product == "unknown":
                # 其他 unknown 文件：尝试用 chunk 内容兜底识别
                chunk_context = "\n".join([
                    manual_title,
                    section_title,
                    " / ".join(section_path),
                    chunk_text,
                ])
                detected = detect_product_from_text(chunk_context)

                if detected != "unknown":
                    chunk_product = detected

            all_chunks.append({
                "chunk_id": make_chunk_id(chunk_product, source_file, chunk_index),
                "product": chunk_product,
                "manual_name": manual_name,
                "manual_title": manual_title,
                "language": language,
                "section_title": section_title,
                "section_path": section_path,
                "text": chunk_text,
                "source_file": source_file,
                "file_path": file_path,
                "chunk_index": chunk_index,
                "char_count": len(chunk_text),
                "has_pic": has_pic,
                "image_paths": [],
            })

            chunk_index += 1

    return all_chunks