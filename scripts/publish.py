#!/usr/bin/env python3
"""
小红书自动发布脚本

支持两种调用方式：
1. 命令行：python publish.py "red：内容" [--image 路径]
2. 模块导入：from publish import handle_red_message
"""

import sys
import os
import json
import subprocess
import yaml
from pathlib import Path

# 添加 utils 到路径
sys.path.insert(0, str(Path(__file__).parent.parent / "utils"))

from xhs_style import convert_to_xhs_style


def load_config(config_path: str = "config/config.yaml") -> dict:
    """加载配置"""
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    return config


def parse_red_message(message: str) -> str:
    """解析 red：前缀消息"""
    if message.startswith("red："):
        return message[3:].strip()
    elif message.startswith("red:"):
        return message[4:].strip()
    else:
        return message.strip()


def extract_image_path(content: str) -> tuple:
    """
    从内容中提取图片路径/URL

    返回: (clean_content, image_path_or_url)
    """
    # 检测方括号格式 [图片路径]
    import re
    match = re.search(r'\[(https?://|file://)[^\]]+\]', content)
    if match:
        image = match.group(1) + match.group(0)[len(match.group(1)):-1]
        clean_content = re.sub(r'\[[^\]]+\]', '', content).strip()
        return clean_content, image

    # 检测独立行
    lines = content.split('\n')
    last_line = lines[-1].strip()
    if last_line.startswith(("http://", "https://", "file://")):
        return '\n'.join(lines[:-1]).strip(), last_line

    return content, None


def generate_xhs_note(message: str, config: dict, explicit_image: str = None) -> dict:
    """
    生成小红书笔记

    返回: {title, content, images, tags}
    """
    # 1. 解析内容（去掉 red 前缀）
    raw_content = parse_red_message(message)

    # 2. 提取图片
    clean_content, extracted_image = extract_image_path(raw_content)
    image = explicit_image or extracted_image

    # 3. 风格转换
    style_config = {
        "mode": config.get("xiaohongshu", {}).get("style_mode", "normal"),
        "add_emoji": config.get("xiaohongshu", {}).get("add_emoji", True),
        "default_tags": config.get("xiaohongshu", {}).get("default_tags", ["日常", "记录"])
    }

    note = convert_to_xhs_style(
        clean_content,
        mode=style_config["mode"],
        add_emoji=style_config["add_emoji"],
        default_tags=style_config["default_tags"]
    )

    # 4. 确定图片
    if not image:
        image = config.get("xiaohongshu", {}).get("placeholder_image", "https://dummyimage.com/1080x1920/000/fff.png&text=OpenClaw")

    # 5. 组装结果
    return {
        "title": note["title"],
        "content": note["body"],
        "images": [image] if isinstance(image, str) else image,
        "tags": note["tags"]
    }


def publish_to_xiaohongshu(note: dict) -> dict:
    """
    调用小红书 MCP 发布

    返回: {success: bool, message: str, post_id?: str}
    """
    try:
        # 使用 mcporter 调用
        args = [
            "mcporter", "call", "xiaohongshu.publish_content",
            f"content={note['content']}",
            f"title={note['title']}",
            f"images={json.dumps(note['images'])}"
        ]

        result = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=60
        )

        if result.returncode == 0:
            return {
                "success": True,
                "message": "发布成功",
                "output": result.stdout
            }
        else:
            return {
                "success": False,
                "message": f"发布失败: {result.stderr}",
                "output": result.stderr
            }
    except Exception as e:
        return {
            "success": False,
            "message": f"异常: {str(e)}"
        }


def handle_red_message(message: str, image: str = None, config_path: str = "config/config.yaml") -> dict:
    """
    处理 red：消息的完整流程

    参数:
        message: 原始消息（带 red：前缀）
        image: 可选的图片路径/URL
        config_path: 配置文件路径

    返回:
        发布结果字典
    """
    # 加载配置
    config = load_config(config_path)

    # 生成笔记
    note = generate_xhs_note(message, config, explicit_image=image)

    # 打印预览
    print("=" * 50)
    print("📱 小红书发布预览")
    print("=" * 50)
    print(f"标题: {note['title']}")
    print(f"正文:\n{note['content']}")
    print(f"图片: {note['images'][0] if note['images'] else '无'}")
    print("=" * 50)

    # 确认发布
    confirm = input("确认发布？(y/N): ").strip().lower()
    if confirm != 'y':
        return {"success": False, "message": "用户取消"}

    # 发布
    return publish_to_xiaohongshu(note)


def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("用法: python publish.py 'red：内容' [--image 图片路径]")
        sys.exit(1)

    message = sys.argv[1]
    image = None

    # 解析参数
    if len(sys.argv) > 2:
        for i, arg in enumerate(sys.argv[2:]):
            if arg == "--image" and i + 2 < len(sys.argv):
                image = sys.argv[i + 3]

    result = handle_red_message(message, image=image)

    if result["success"]:
        print("✅ 发布成功！")
        print(result.get("output", ""))
    else:
        print("❌ 发布失败:", result["message"])
        sys.exit(1)


if __name__ == "__main__":
    main()
