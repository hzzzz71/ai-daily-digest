# 🤖 AI Daily Digest — 每日智能信息收集与反思系统

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/downloads/)

> **全自动化的每日 AI 资讯工作流：收集 → 筛选 → 翻译 → 分类 → 存储 → 推送 → 反思**

覆盖 **新闻/RSS、小红书、YouTube、B站、抖音热榜、arXiv 论文** 六大渠道，最终输出结构化日报到 **飞书群 + 飞书表格 + 本地反思文档**。

---

## ✨ 核心特性

- **📡 六路并行采集** — 新闻 RSS（10+源）、YouTube 频道、B站热搜/热门、抖音热榜、小红书博主追踪、arXiv AI 论文
- **🧠 LLM 智能处理** — 信息价值判断 → 中文翻译/摘要 → 三级分类，支持多模型（MiniMax / DeepSeek 等）
- **📤 多端输出** — 飞书群卡片推送 + 飞书多维表格归档 + 本地 Markdown 反思文档
- **🔥 反思引擎** ⭐ — 自动生成每日深度反思：最爱TOP3 / 最烦TOP3 / 学到了什么 / 隐藏情报 / 今日画像
- **🔄 历史上下文** — 反思自动读取最近3天历史，关联演变趋势
- **🛡️ 优雅降级** — 任一渠道失败不影响其他渠道，自动重试 + 指数退避
- **⚙️ 全配置化** — 所有密钥通过 `.env` 管理，零硬编码，开箱即配

---

## 🏗️ 架构概览

```
┌─────────────────────────────────────────────────────────┐
│                    数据采集层 (Phase 1)                    │
├──────────────┬──────────────┬───────────────────────────┤
│  新闻/RSS组   │   社交媒体组    │       视频/论文/短视频组     │
│  10+ RSS源    │ 小红书(博主追踪) │ YouTube(12频道)           │
│              │              │ arXiv CS.AI论文            │
│              │              │ B站热搜/热门               │
│              │              │ 抖音热榜                   │
└──────┬───────┴──────┬───────┴───────────┬───────────────┘
       │              │                   │
       └──────────────┼───────────────────┘
                      ▼
┌─────────────────────────────────────────────────────────┐
│                 LLM 处理流水线 (Phase 2)                  │
│  价值判断 → 翻译摘要 → 三级分类 → 合并去重                │
│  支持模型: MiniMax-M2.7 / M2.5 / DeepSeek-Chat          │
└──────────────────────┬──────────────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────────────┐
│                 输出与分发层 (Phase 3-4)                  │
├───────────────┬──────────────┬──────────────────────────┤
│ 🗞️ AI资讯小报  │  🧠 AI干货小报  │  🔥 AI热点榜             │
│ (产品+新闻+视频)│ (研究+深度+KOL)│ (热门+精选+爆款)          │
├───────────────┴──────────────┴──────────────────────────┤
│              📝 每日反思文档 (+ 历史上下文对比)              │
│              📊 飞书多维表格归档                           │
└─────────────────────────────────────────────────────────┘
```

---

## 🚀 快速开始

### 前置条件

- **Python 3.9+**
- 一个 LLM API Key（至少一个，推荐 MiniMax 或 DeepSeek）
- （可选）飞书机器人 Webhook + 应用凭证
- （可选）YouTube Data API Key
- （可选）小红书 xhs-MCP 登录态

### 安装

```bash
# 克隆仓库
git clone https://github.com/YOUR_USERNAME/ai-daily-digest.git
cd ai-daily-digest

# 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate   # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install requests feedparser python-dateutil
```

### 配置

```bash
# 复制配置模板
cp .env.example .env

# 编辑 .env，填入你的凭证
```

**`.env` 最简配置（仅采集+本地输出）：**

```env
# 必填：LLM 配置（至少一组）
LLM_MODEL=DeepSeek-Chat
LLM_BASE_URL=https://api.deepseek.com
LLM_API_KEY=sk-your-deepseek-key-here
```

完整配置选项见 [`.env.example`](.env.example)。

### 运行

```bash
# 全量采集
python scripts/collect.py

# 仅采集特定渠道
python scripts/collect.py --news           # 新闻/RSS
python scripts/collect.py --bilibili        # B站
python scripts/collect.py --douyin          # 抖音
python scripts/collect.py --youtube         # YouTube
python scripts/collect.py --xiaohongshu     # 小红书

# 试运行（不推送飞书）
python scripts/collect.py --dry-run
```

---

## 📁 项目结构

```
ai-daily-digest/
├── SKILL.md                        # Skill 定义文件（WorkBuddy 格式）
├── README.md                       # 本文件
├── LICENSE                         # MIT 开源协议
├── .gitignore                      # Git 排除规则
├── .env.example                    # 环境变量配置模板 ← 复制为 .env 使用
│
├── scripts/
│   └── collect.py                  # 主采集脚本（可独立运行）
│
├── references/
│   ├── channels.md                 # 渠道配置说明（RSS源/博主列表/频道ID）
│   └── prompts.md                  # LLM 提示词模板（翻译/分类/筛选/反思）
│
└── assets/
    └── reflection_template.md      # 反思文档输出模板
```

---

## 📡 数据源详情

| 渠道 | 数据源 | 依赖 | 预估产出 |
|------|--------|------|---------|
| 新闻/RSS | The Verge, TechCrunch, Ars Technica, Reuters, BBC, TLDR AI, HN, HF, OpenAI Blog, Rundown AI | 无 | ~20-40条/天 |
| YouTube | 频道RSS + Search API | `YOUTUBE_API_KEY` | ~10-15条/天 |
| 小红书 | xhs-MCP 浏览器自动化 | xhs-MCP + 登录态 | ~3-9条/天 |
| B站 | 官方API（热搜+热门视频） | 无 | TOP 3/天 |
| 抖音热榜 | xxapi.cn 公开API | 无 | TOP 3/天 |
| arXiv | arXiv API + LLM筛选 | 无 | 3篇推荐/天 |

> 各渠道独立运行，任一失败不影响整体流程。

---

## 🧩 输出物

### 飞书群推送（4张卡片）

| 卡片 | 内容 |
|------|------|
| 🗞️ **AI资讯小报** | 产品发布/更新 + 行业新闻 + 视频资讯 |
| 🧠 **AI干货小报** | 博客/研究/深度报道 + KOL动态 |
| 🔥 **AI热点榜** | YouTube热门(>20w播放) + 小红书精选 + 抖音/B站爆款 |
| 📝 **每日反思** | 最爱TOP3 / 最烦TOP3 / 学到了什么 / 隐藏情报 / 今日画像 |

### 本地文件

- **反思文档**: `./output/YYYY-MM-DD-reflection.md` — 深度反思日记
- **原始数据**: `./output/YYYY-MM-DD-raw.json` — 未处理的原始采集数据

---

## 🔧 高级配置

### 自定义 RSS 源

编辑 `references/channels.md` Section A，添加或移除 RSS URL：

```markdown
### 你的自定义源
- "我的博客" = "https://your-blog.com/feed.xml"
- "公司新闻" = "https://your-company.com/news/rss"
```

### 自定义小红书博主

在 `.env` 中设置：

```env
XIAOHONGSHU_USERS=博主A,博主B,博主C,你想追踪的任何人
```

### 切换 LLM 提供商

本项目使用 OpenAI 兼容接口，支持任意兼容提供商：

```env
# 方案A: DeepSeek（便宜好用，推荐用于反思）
DEEP_MODEL=DeepSeek-Chat
DEEP_BASE_URL=https://api.deepseek.com
DEEP_API_KEY=sk-xxx

# 方案B: OpenAI
LLM_MODEL=gpt-4o-mini
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=sk-xxx

# 方案C: 其他兼容接口（如 Ollama 本地部署）
LLM_MODEL=qwen2.5:7b
LLM_BASE_URL=http://localhost:11434/v1
LLM_API_KEY=ollama
```

### 自定义关键词过滤

编辑 `scripts/collect.py` 中的 `AI_TECH_KEYWORDS` 列表来调整 B站/抖音的筛选逻辑。

---

## 🚨 已知问题 & 注意事项

1. **小红书 xhs-MCP** 依赖浏览器自动化，可能因反爬策略失效，需手动重新登录
2. **PowerShell CLIXML 噪声** — Windows 下执行 xhs-MCP 会混入 CLIXML 垃圾数据，脚本中已内置清理函数；推荐用 `cmd /c` 执行绕过
3. **RSSHub 限流** — 默认使用公共实例 `rsshub.app`，高频请求可能被限速。建议自建 RSSHub 实例或更换为其他 RSS 聚合服务
4. **飞书 Webhook 频率限制** — 每分钟最多 5 条消息，本系统单次推送不超过此限制

---

## 🤝 贡献指南

欢迎 Issue 和 PR！主要方向：

- 🔌 新增数据源接入（Reddit、即刻、知乎、Product Hunt 等）
- 🎨 优化提示词模板，提升分类/翻译质量
- 🐛 修复各渠道采集稳定性问题
- 📝 补充多语言支持（英文/日文日报）

---

## 📄 License

[MIT](LICENSE) © 2026 AI Daily Digest Contributors

---

## 🙏 致谢

- [RSSHub](https://github.com/DIYgod/RSSHub) — 万物皆可 RSS
- [xhs-mcp](https://github.com/nicepkg/xhs-mcp) — 小红书 MCP 工具
- [feedparser](https://github.com/kurtmckee/feedparser) — Python RSS 解析库
- [飞书开放平台](https://open.feishu.cn/) — 文档/机器人/Webhook 能力

---

<p align="center">
  <sub>Built with ❤️ by the AI Daily Digest community</sub>
</p>
