---
name: xiaohongshu-publisher
description: 自动发布内容到小红书，支持飞书指令监听和自动风格转换
metadata:
  version: 1.0.0
  author: OpenClaw Agent
  license: MIT
---

# 小红书自动发布 Skill

为 OpenClaw 添加小红书自动发布能力。监听飞书消息中的 `red：` 前缀，自动转换为小红书风格并发布。

## 功能特点

- ✅ 自动监听飞书 `red：` 前缀消息
- ✅ 内容自动转换为小红书风格（标题 + emoji + 分段 + 标签）
- ✅ 支持占位图发布（解决纯文字限制）
- ✅ 可配置真实图片路径/URL
- ✅ 基于小红书 MCP 服务，稳定可靠

## 要求

- Docker 已安装并运行
- 小红书 MCP 容器已启动：`docker run -d --name xiaohongshu-mcp -p 18060:18060 xpzouying/xiaohongshu-mcp`
- mcporter 已配置：`mcporter config add xiaohongshu http://localhost:18060/mcp`
- 已登录小红书（通过 Cookie-Editor 或扫码）

## 安装

### 自动安装（推荐）

```bash
# 克隆 Skill
git clone https://github.com/786440445/clawd-skills.git
cd clawd-skills/xiaohongshu-publisher

# 运行安装脚本
./install.sh
```

### 手动安装

1. 将此 Skill 复制到 `~/.agents/skills/` 或 `~/.clawd/skills/`
2. 确保配置正确（见 config/config.yaml）
3. 重启 OpenClaw

## 使用方法

### 在飞书群中使用

发送消息以 `red：` 开头：
```
red：今天去了新咖啡馆，环境超好！☕️
```

Agent 会自动：
1. 提取内容「今天去了新咖啡馆，环境超好！☕️」
2. 转换为小红书风格
3. 用占位图发布到小红书

### 带图片发布

在消息中附加图片路径或 URL：
```
red：文案内容 [图片路径或URL]
```

例如：
```
red：这家店太火了！排队半小时 [file:///Users/xxx/cafe.jpg]
```
或
```
red：好天气！[https://example.com/sunny.jpg]
```

## 配置

编辑 `config/config.yaml`：

```yaml
xiaohongshu:
  placeholder_image: "https://dummyimage.com/1080x1920/000/fff.png&text=OpenClaw"  # 占位图URL
  default_tags: ["日常", "记录"]  # 默认标签
  add_emoji: true  # 是否添加emoji
  style_mode: "normal"  # normal | simple | vivid
```

### 风格模式

- **normal**：标准小红书风格（emoji + 分段 + 标签）
- **simple**：简洁风格（少emoji，少分段）
- **vivid**：活泼风格（多emoji，夸张语气）

## 自动风格转换示例

**输入**：
```
red：今天天气真好，适合出去走走
```

**输出标题**：`今天天气真好！☀️`

**输出正文**：
```
✨ 天气超级棒的一天！

今天阳光明媚，温度适宜
特别适合外出散步放松～

建议大家多出门走走
感受大自然的美好！
#日常 #天气 #生活
```

## 故障排除

### 发布失败
- 检查 Docker 容器是否运行：`docker ps | grep xiaohongshu-mcp`
- 检查登录状态：`mcporter call 'xiaohongshu.check_login_status()'`
- 查看容器日志：`docker logs xiaohongshu-mcp`

### Cookie 过期
重新用 Cookie-Editor 导出并替换 `xhs-data/cookies.json`，然后重启容器：`docker restart xiaohongshu-mcp`

### 图片下载失败
检查图片 URL 是否可访问，或改用本地绝对路径。

## Tools

本 Skill 提供以下工具：

### `xhs.publish(content, [image], title?)`
发布小红书笔记

**参数**：
- `content` (string): 笔记正文（不含 red 前缀）
- `image` (string, 可选): 图片URL或本地路径，不提供则用占位图
- `title` (string, 可选): 标题，不提供则自动生成

**示例**：
```bash
mcporter call 'xhs.publish' content="今天好开心" image="/path/photo.jpg"
```

### `xhs.style_convert(content, mode?)`
将普通内容转换为小红书风格

**参数**：
- `content` (string): 原始内容
- `mode` (string): 风格模式（normal/simple/vivid）

**示例**：
```bash
mcporter call 'xhs.style_convert' content="今天天气很好"
```

## 高级：自定义钩子

你可以扩展此 Skill 的行为：

- 修改 `scripts/publish.py` 中的 `convert_to_xhs_style()` 函数，调整风格
- 修改 `scripts/publish.py` 中的标题生成逻辑
- 添加标签提取规则（在 `utils/xhs_style.py`）

## License

MIT
