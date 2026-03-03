#!/usr/bin/env python3
"""
小红书风格转换工具
将普通文本转换为小红书笔记风格
"""

import random
from typing import List, Optional

# Emoji 库
EMOJI_SET = {
    "normal": ["✨", "💫", "🌟", "🦄", "💖", "🔥", "💐", "🎀", "☕️", "📸", "🎯", "💡"],
    "prefix": ["✨", "🌟", "💫", "🦄", "💝"],
    "suffix": ["💫", "✨", "🌟", "🦄", "💕"]
}


def convert_to_xhs_style(
    content: str,
    mode: str = "normal",
    add_emoji: bool = True,
    default_tags: List[str] = None,
    extract_tags: bool = True
) -> dict:
    """
    将普通内容转换为小红书风格

    Args:
        content: 原始内容
        mode: 风格模式 (normal/simple/vivid)
        add_emoji: 是否添加 emoji
        default_tags: 默认标签列表
        extract_tags: 是否从内容中提取 #tag

    Returns:
        dict: {title, body, tags}
    """
    if default_tags is None:
        default_tags = ["日常", "记录"]

    # 1. 清理内容
    clean_content = content.strip()

    # 2. 提取已有标签
    tags = []
    if extract_tags:
        import re
        found_tags = re.findall(r'#([\\w\\u4e00-\\u9fa5]+)', clean_content)
        tags = [t for t in found_tags]
        # 从正文中移除标签
        clean_content = re.sub(r'#[\\w\\u4e00-\\u9fa5]+', '', clean_content).strip()

    # 3. 生成标题
    title = generate_title(clean_content, add_emoji=add_emoji, mode=mode)

    # 4. 转换正文
    body = convert_body(clean_content, mode=mode, add_emoji=add_emoji)

    # 5. 组合标签
    if tags:
        all_tags = tags + [t for t in default_tags if t not in tags]
    else:
        all_tags = default_tags

    # 6. 添加标签到正文
    tag_string = " ".join([f"#{t}" for t in all_tags[:5]])  # 最多5个标签
    body = f"{body}\n\n{tag_string}"

    return {
        "title": title,
        "body": body,
        "tags": all_tags
    }


def generate_title(content: str, add_emoji: bool = True, mode: str = "normal") -> str:
    """生成小红书风格标题"""
    # 取第一句或前20字
    first_sentence = content.split('\n')[0].strip()
    if len(first_sentence) > 20:
        title = first_sentence[:20] + "..."
    else:
        title = first_sentence

    # 添加 emoji
    if add_emoji and mode != "simple":
        emojis = EMOJI_SET["prefix"]
        if random.random() > 0.5:
            title = random.choice(emojis) + " " + title
        else:
            title = title + " " + random.choice(emojis)

    # Vivid 模式更夸张
    if mode == "vivid":
        if not title.endswith(("！", "!", "?")):
            title += "！"

    return title


def convert_body(content: str, mode: str = "normal", add_emoji: bool = True) -> str:
    """转换正文"""
    lines = content.split('\n')
    result = []

    # 开头加 emoji（可选）
    if add_emoji and mode != "simple" and random.random() > 0.3:
        result.append(random.choice(EMOJI_SET["prefix"]) + "\n")

    # 处理每一行
    for i, line in enumerate(lines):
        line = line.strip()
        if not line:
            result.append("")
            continue

        # 根据 mode 调整语气
        if mode == "vivid":
            # 活泼模式：添加更多修饰词
            if i == 0 and not line.startswith(("✨", "🌟", "💫")):
                line = "✨ " + line
        elif mode == "simple":
            # 简洁模式：去掉多余空行
            result.append(line)
            continue

        # 添加换行和缩进感
        result.append(line)

        # 非最后一行加空行（分段）
        if i < len(lines) - 1 and mode != "simple":
            result.append("")

    # 结尾加总结句（可选，vivid 模式）
    if mode == "vivid" and random.random() > 0.5:
        result.append("\n💫 强烈推荐大家试试！")

    return "\n".join(result).strip()


def extract_tags(content: str) -> List[str]:
    """从内容中提取 #标签"""
    import re
    tags = re.findall(r'#([\\w\\u4e00-\\u9fa5]+)', content)
    return tags


if __name__ == "__main__":
    # 测试
    test_content = "今天去了新咖啡馆，环境超好！☕️"
    result = convert_to_xhs_style(test_content, mode="normal", add_emoji=True)
    print("Title:", result["title"])
    print("Body:\n", result["body"])
    print("Tags:", result["tags"])
