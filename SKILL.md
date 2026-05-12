---
name: ai-daily-digest
description: 每日AI信息自动收集、整理、发送与反思系统。支持多渠道信息源（小红书xhs-MCP、YouTube Data API v3、新闻RSS源、arXiv论文、B站/抖音热榜），使用多模型LLM进行智能筛选翻译分类，飞书多维表格存储+飞书机器人推送+每日反思文档，支持定时自动执行。触发词：每日信息收集、AI日报、信息聚合、daily digest、每日资讯、AI热点收集、新闻聚合、RSS订阅、信息摘要、每日简报
---

# AI Daily Digest — 每日智能信息收集与反思系统

## 概述

本Skill实现全自动化的每日信息工作流：**收集 → 筛选 → 翻译 → 分类 → 存储 → 推送 → 反思**。覆盖新闻RSS、社交媒体（小红书/B站/抖音）、视频平台（YouTube）、学术论文（arXiv）等多类渠道，最终输出结构化日报到飞书群 + 飞书表格归档 + 反思记忆文档。

### ✨ 核心亮点

- **6路并行采集** — 新闻RSS / 小红书博主 / YouTube频道 / arXiv论文 / B站热搜 / 抖音热榜
- **多模型LLM处理** — 支持任意OpenAI兼容API（MiniMax/DeepSeek/OpenAI/Claude等）
- **智能反思引擎** — 基于当天全部数据+历史上下文生成深度反思文档
- **飞书双通道输出** — 多维表格归档 + Webhook群推送（4张结构化卡片）

## 快速开始

### 1. 环境要求

```bash
# Python 依赖（用于独立脚本运行）
pip install requests feedparser python-dateutil

# Node.js 依赖（用于小红书xhs-MCP）
npx xhs-mcp --version   # 首次运行会自动安装
```

### 2. 配置凭证

复制配置模板并填入你的密钥：

```bash
cp .env.example .env
# 编辑 .env 文件，填入所有必要的 API Key 和 Token
```

> ⚠️ **安全提醒**: `.env` 文件包含敏感凭证，请确保已添加到 `.gitignore`！

### 3. 配置渠道

编辑 `references/channels.md`：
- Section A: 配置你要追踪的 RSS 新闻/博客源
- Section B: 配置小红书博主列表和账号凭证
- Section C: 配置 YouTube 频道列表和 API Key
- Section E: 配置 LLM 模型和 API 密钥
- Section F: 配置飞书 Webhook 和多维表格

## 核心架构

### 数据流总览

```
┌──────────────────┬─────────────────┬──────────────────┬──────────────┐
│   新闻/RSS组      │    社交媒体组     │   视频/论文组     │   短视频组    │
├──────────────────┼─────────────────┼──────────────────┼──────────────┤
│ 5新闻 + 5博客 RSS │ 小红书(xhs-MCP)  │ YouTube(12频道)   │ B站热搜+热门  │
│ The Verge        │ 按博主搜索追踪    │ arXiv AI论文      │ 抖音热榜     │
│ TechCrunch       │                 │                  │             │
│ Ars Technica     │                 │                  │             │
│ Reuters / BBC    │                 │                  │             │
│ TLDR / HN / HF   │                 │                  │             │
└──────────────────┴─────────────────┴──────────────────┴──────────────┘
         │                │                │               │
         └───────────────┴────────────────┴───────────────┘
                          │
                   ┌──────▼──────┐
                   │ LLM 处理流水线 │
                   │ ·价值筛选     │
                   │ ·翻译摘要     │
                   │ ·三级分类     │
                   └──────┬──────┘
                          │
              ┌───────────┼───────────┐
              ▼           ▼           ▼
        飞书表格归档   飞书群推送    反思文档(.md)
        (全量存储)   (4张卡片)    (本地+群推)
```

### Phase 1: 数据收集（并行执行）

按渠道分组，各渠道间并行采集。每个渠道失败不影响其他渠道。

#### 1.1 新闻/RSS源采集
对所有新闻/博客RSS源执行HTTP GET，解析XML/Atom：
- 提取字段：`title, content, link, date, author`
- 按24小时时间窗口过滤
- 失败的源记录日志但不阻断流程

完整RSS源列表见 `references/channels.md` Section A。

#### 1.2 小红书采集（xhs-MCP 方案）

使用 [xhs-mcp](https://github.com/Algovate/xhs-mcp) 工具通过浏览器自动化获取笔记数据。

**前置条件**：
```bash
npx xhs-mcp status          # 检查登录态
npx xhs-mcp login --timeout 120   # 登录（如需）
```

**采集策略**：
- 按博主名称逐一搜索，过滤24小时内新笔记
- 每位博主最多取最新1-2条
- 控制请求频率（5-8秒间隔），避免触发反爬

博主列表见 `references/channels.md` Section B。

> ⚠️ **CLIXML 问题**：PowerShell 执行 npx 会混入 CLIXML 垃圾数据。推荐使用 `cmd /c "npx xhs-mcp ..."` 执行避免此问题。

#### 1.3 YouTube数据采集

两个子任务：
- **频道更新**: 对每个频道用RSS feed获取最新视频
- **AI热点搜索**: 用YouTube Data API v3搜索热门AI视频
- 批量查询视频统计，筛选播放量 > 200,000 的热门内容

需要配置 YouTube Data API Key（[申请地址](https://console.cloud.google.com/apis/credentials)）。频道列表见 `references/channels.md` Section D。

#### 1.4 B站 & 抖音热榜

- **B站**: 官方API（无需key）— 热搜20词 + 热门视频20条，AI关键词筛选TOP N
- **抖音**: xxapi.cn免费API（无需key）— 热榜50条，AI关键词筛选TOP N

#### 1.5 arXiv论文采集

默认模式：从当日新闻中提取热门关键词 → 搜索arXiv CS.AI近7天论文 → LLM筛选3篇最有价值的并生成推荐理由。
指定主题模式：直接围绕用户给定主题搜索。

### Phase 2: LLM处理流水线

对每条原始数据依次执行：

1. **信息价值判断** → 过滤无价值内容（广告、纯水文、无关内容）
2. **中文翻译/摘要** → 英→中，长文压缩为60-80字摘要
3. **三级分类** → `产品发布/更新` / `博客/研究/评论/深度报道` / `其他`
4. **板块标记** → 自动归属到对应来源板块

支持多模型策略（见 `references/channels.md` Section E）：

| 模型 | 用途 | 推荐场景 |
|------|------|---------|
| **主力模型** (默认) | 翻译、分类、筛选 | 大多数任务 |
| **轻量模型** | 简单判断任务 | 快速筛选 |
| **强推理模型** | 长文反思生成 | 反思文档 |

**超时配置**: 默认300秒（5分钟）
**重试机制**: 3次指数退避（10s → 30s → 60s）

Prompt模板见 `references/prompts.md`。

### Phase 3: 输出与分发

#### 3.1 飞书多维表格写入

每条处理后的数据写入飞书表格，字段结构：
```
标题 | 内容 | 日期 | 链接 | 来源 | 板块 | 分类
```

#### 3.2 飞书群消息推送

生成4张Markdown卡片，分别推送：

| 卡片 | 内容 |
|------|------|
| **🗞️ AI资讯小报** | 产品发布/更新 + 行业新闻 + 油管视频 |
| **🧠 AI干货小报** | 博客/研究/深度报道 + KOL动态 |
| **🔥 AI热点榜** | YouTube热门 + 小红书精选 + B站/抖音爆款 |

#### 3.3 论文推荐（独立模块）

- 默认模式：AI根据当日热点趋势自选主题，推荐3篇相关论文
- 指定模式：围绕用户给的主题从arXiv检索推荐3篇
- 输出格式：中文标题 + 英文原标题 + 核心贡献(一句话) + 链接 + 推荐理由

### Phase 4: 反思记忆文档 ✨

这是本Skill的核心差异化功能。基于当天全部数据**+最近3天的历史反思**生成深度反思文档。

**历史上下文机制**：
- 执行前先读取最近3天的反思文档
- 提取历史文档中的关键事件、预测、趋势信号
- 将历史摘要注入到反思prompt中
- 反思可以关联前后演变、验证/推翻之前的预测、发现跨日趋势

**输出位置（两处）**：
1. **本地文件**：`{OUTPUT_DIR}/YYYY-MM-DD-reflection.md`
2. **飞书群推送（第4张卡片）**：作为文本消息发送到飞书群

**文档结构**：
- Part 0: 历史上下文回顾（🆕）
- Part 1: 🟢 今日最爱的内容 TOP 3
- Part 2: 🔴 今日最讨厌的内容 TOP 3
- Part 3: 💡 今天学到了什么
- Part 4: 🔍 隐藏情报（Between the Lines）
- Part 5: 👤 今日画像 + 明日预告

使用 `prompts.md` 第8节 Prompt，生成完整的深度反思文档（约2000-4000字）。

### Step 5: 完成报告

向用户输出执行摘要：各渠道采集数量统计、成功/失败情况、反思文档路径、异常/限流告警。

---

## 降级策略

任一渠道失败不会阻断整个流程：

| 场景 | 处理方式 |
|------|---------|
| RSS源不可达 | 记录日志，跳过该源 |
| 小红书登录失效 | 自动重登录，失败则标注"⚠️ 小红书源登录失效" |
| YouTube API超时 | 跳过YouTube，其他渠道正常 |
| LLM调用失败 | 3次重试后仍失败则降级为模板输出 |
| 飞书推送失败 | 本地保存完整数据，下次补发 |

---

## 文件索引

| 文件 | 用途 |
|------|------|
| `.env.example` | 环境变量配置模板（所有密钥占位符） |
| `references/channels.md` | 渠道配置：RSS源URL、博主ID、频道ID、API端点等 |
| `references/prompts.md` | LLM提示词模板：翻译、分类、价值判断、反思、论文推荐 |
| `scripts/collect.py` | 主采集脚本（可选，用于命令行手动触发） |
| `assets/reflection_template.md` | 反思文档输出模板 |

---

## 使用方式

### 方式一：WorkBuddy Skill 自动调度（推荐）

在 WorkBuddy 中创建定时自动化任务，每天早8点自动执行本Skill。

### 方式二：命令行手动运行

```bash
python scripts/collect.py              # 全量采集（默认）
python scripts/collect.py --news       # 仅新闻/RSS源
python scripts/collect.py --xiaohongshu # 仅小红书
python scripts/collect.py --youtube    # 仅YouTube
python scripts/collect.py --bilibili   # 仅B站
python scripts/collect.py --douyin     # 仅抖音热榜
python scripts/collect.py --dry-run     # 试运行，不写入飞书不推送
```

---

## 注意事项

1. **API Key 安全** — 所有密钥通过环境变量传入，不要硬编码在代码中
2. **飞书Webhook限速** — 建议每天最多推送1次（定时任务 + 手动测试）
3. **小红书反爬** — xhs-MCP 是浏览器自动化工具，控制请求频率避免封号
4. **反思质量** — 这是核心差异化功能，建议使用强推理模型生成
5. **LLM成本控制** — MiniMax M2.5 用于简单判断可降低成本；DeepSeek 用于反思提升质量

## License

MIT License — 详见 [LICENSE](LICENSE) 文件。
