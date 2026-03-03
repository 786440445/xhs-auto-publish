#!/bin/bash

# 小红书发布 Skill 安装脚本

set -e

echo "🚀 正在安装 小红书自动发布 Skill..."

# 1. 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 python3，请先安装 Python 3.8+"
    exit 1
fi

# 2. 检查依赖
echo "📦 检查依赖..."
pip3 install -q pyyaml 2>/dev/null || pip install pyyaml

# 3. 检查 mcporter
if ! command -v mcporter &> /dev/null; then
    echo "⚠️  mcporter 未安装，请先安装 Agent Reach"
    echo "   安装命令: pipx install https://github.com/Panniantong/agent-reach/archive/main.zip"
    exit 1
fi

# 4. 检查小红书 MCP
if ! docker ps | grep -q xiaohongshu-mcp; then
    echo "⚠️  小红书 MCP 容器未运行"
    echo "   请先运行: docker run -d --name xiaohongshu-mcp -p 18060:18060 xpzouying/xiaohongshu-mcp"
    echo "   并配置: mcporter config add xiaohongshu http://localhost:18060/mcp"
    exit 1
fi

# 5. 检查登录状态
echo "🔐 检查小红书登录状态..."
if ! mcporter call 'xiaohongshu.check_login_status()' &>/dev/null; then
    echo "⚠️  未检测到登录状态"
    echo "   请先用 Cookie-Editor 导出 cookies.json 到 xhs-data/ 目录"
    echo "   或访问 http://localhost:18060 扫码登录"
    exit 1
fi

echo "✅ 登录状态正常"

# 6. 创建符号链接（如果 Skill 安装到 ~/.agents/skills/）
if [ -d "$HOME/.agents/skills" ]; then
    echo "🔗 创建符号链接到 ~/.agents/skills/"
    ln -sf "$(pwd)" "$HOME/.agents/skills/xiaohongshu-publisher"
fi

# 7. 完成
echo ""
echo "✅ 安装完成！"
echo ""
echo "📖 使用方法："
echo "  - 在飞书群发送: red：你的内容"
echo "  - 或命令行测试: python3 scripts/publish.py 'red：测试内容'"
echo ""
echo "⚙️  配置: 编辑 config/config.yaml"
echo ""
