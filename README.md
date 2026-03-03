# xhs-auto-publish

OpenClaw 的小红书自动发布技能，支持飞书指令监听和自动风格转换。

## 快速开始

### 1. 前置条件

- ✅ Docker Desktop 已安装并运行
- ✅ 小红书 MCP 容器已启动
- ✅ mcporter 已配置
- ✅ 已登录小红书（cookie 保存）

### 2. 安装 Skill

```bash
cd ~/.agents/skills/
git clone <your-repo-url> xiaohongshu-publisher
# 或手动复制文件到 ~/.clawd/skills/
```

### 3. 配置

编辑 `config/config.yaml`，确保占位图 URL 等配置符合需求。

### 4. 重启 OpenClaw

重启后即可在飞书群中使用 `red：` 指令。

---

## 使用方式

### 基础用法

在飞书群里发送：
```
red：今天去了新咖啡馆，环境超好！☕️
```

### 带图片

```
red：文案内容 [图片路径或URL]
```

---

## 技术架构

```
飞书消息 → OpenClaw 监听 → 解析 red： → 风格转换 → 调用小红书MCP → 发布成功
                        ↓
                   可选：图片上传
```

### 核心文件

| 文件 | 说明 |
|------|------|
| `SKILL.md` | Skill 定义和元数据 |
| `scripts/publish.py` | 主发布逻辑 |
| `utils/xhs_style.py` | 小红书风格转换算法 |
| `config/config.yaml` | 配置文件（占位图、标签等） |

---

## 自定义

### 更换占位图

修改 `config/config.yaml`：
```yaml
placeholder_image: "https://your-image-url.jpg"
```

### 修改风格

编辑 `utils/xhs_style.py`，调整 `convert_to_xhs_style()` 函数。

---

## 验证安装

```bash
# 检查小红书 MCP 是否健康
mcporter list

# 测试登录状态
mcporter call 'xiaohongshu.check_login_status()'

# 测试风格转换
mcporter call 'xhs.style_convert' content="今天天气很好"
```

---

## License

MIT
