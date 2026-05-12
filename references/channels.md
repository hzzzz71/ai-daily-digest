# AI Daily Digest — 渠道配置手册

> ⚠️ **敏感配置文件**：所有密钥和凭证请通过 `.env` 环境变量或本文件中的占位符填入。
> 📅 版本: 2.0 (开源版)
>
> **重要**: 请勿将填入真实密钥后的此文件提交到公开仓库！建议使用 `.env` 文件管理敏感信息。

---

## A. 新闻/博客 RSS 源

### 新闻源（推荐5个）

| # | 来源 | RSS URL | 板块标签 | 优先级 |
|---|------|---------|----------|--------|
| 1 | **The Verge (AI)** | `https://www.theverge.com/rss/ai-artificial-intelligence/index.xml` | 新闻-AI科技 | ⭐⭐⭐ |
| 2 | **TechCrunch (AI)** | `https://techcrunch.com/category/artificial-intelligence/feed/` | 新闻-TechCrunch | ⭐⭐⭐ |
| 3 | **Ars Technica** | `https://feeds.arstechnica.com/arstechnica/index` | 新闻-ArsTechnica | ⭐⭐⭐ |
| 4 | **Reuters Tech** | `https://www.reuters.com/rssFeed/technologyNews` | 新闻-Reuters | ⭐⭐⭐ |
| 5 | **BBC Technology** | `https://feeds.bbci.co.uk/news/technology/rss.xml` | 新闻-BBC | ⭐⭐ |

### 博客源（推荐5个）

| # | 来源 | RSS URL | 板块标签 | 精选理由 |
|---|------|---------|----------|---------|
| 1 | **TLDR AI** | `https://tldr.tech/api/rss/ai` | 博客-TLDR_AI | 每日AI摘要，质量稳定 |
| 2 | **Hacker News (≥100分)** | `https://hnrss.org/frontpage?points=100` | 博客-HackerNews | 社区热度筛选 |
| 3 | **Hugging Face Blog** | `https://huggingface.co/blog/feed` | 博客-HuggingFace | 开源模型一手资讯 |
| 4 | **OpenAI Blog** | `https://openai.com/blog/rss.xml` | 博客-OpenAI | 官方发布必看 |
| 5 | **The Rundown AI** | `https://rss.beehiiv.com/feeds/2R3C6Bt5wj.xml` | 博客-RundownAI | AI工具/产品聚合 |

**预估输出：新闻 ~15-35条 + 博客 ~8-15条 = 共 ~23-50条**

### 自定义扩展

你可以自由增减RSS源。只需在上方表格中添加新行，格式一致即可。

---

## B. 小红书 — xhs-MCP 方案

### 工具信息

| 项目 | 值 |
|------|-----|
| **工具名称** | xhs-mcp ([Algovate/xhs-mcp](https://github.com/Algovate/xhs-mcp)) |
| **文档** | https://algovate.github.io/xhs-mcp/docs/USAGE_GUIDE.html |
| **运行方式** | `npx xhs-mcp {command}` 或 MCP stdio/http 模式 |

### 账号凭证（通过 .env 配置）

```bash
# .env 文件中设置
XHS_PHONE=你的小红书手机号
XHS_PASSWORD=你的小红书密码
```

### 初始化步骤（首次运行前必须执行一次）

```bash
npx xhs-mcp browser        # 启动浏览器实例
npx xhs-mcp login --timeout 120   # 扫码或手机号登录
npx xhs-mcp status         # 验证登录态
```

### CLIXML 问题修复方案

PowerShell执行npx时会混入CLIXML垃圾数据。**解决方法：使用cmd执行**

```powershell
# ✅ 推荐：通过cmd执行，纯JSON无噪声
$output = cmd /c "npx xhs-mcp search -k ""关键词"" 2>nul"
```

### 采集策略：追踪指定博主的新更新

**目标博主列表**（修改为你想追踪的博主）：

| # | 博主标识 | 搜索命令示例 |
|---|---------|-------------|
| 1 | `博主A的用户名` | `npx xhs-mcp search -k "博主A"` |
| 2 | `博主B的用户名` | `npx xhs-mcp search -k "博主B"` |
| 3 | `博主C的用户ID` | `npx xhs-mcp search -k "博主C"` |
| ... | ... | ... |

> 💡 **提示**: 搜索关键词可以是博主的用户名、昵称或数字ID。建议追踪3-9位博主。

**筛选规则**：
- 24小时内新发布的内容
- 每位博主最多取最新1-2条
- 预估总输出：3-9条/天
- 板块标签统一为: `小红书`

### 降级策略

| 场景 | 处理方式 |
|------|---------|
| 登录态失效 | 自动重新登录，失败则标注"⚠️ 小红书源登录失效" |
| 搜索无结果 | 用更多关键词重试一次 |
| 工具崩溃/超时 | 跳过小红书，其他渠道正常执行 |

---

## C. YouTube 配置

### API 凭证（通过 .env 配置）

```bash
# .env 文件中设置
YOUTUBE_API_KEY=你的YouTube_Data_API_Key
```

> 🔑 **申请地址**: [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
> 创建项目 → 启用 YouTube Data API v3 → 创建 API Key

### API 端点

| 端点 | 用途 |
|------|------|
| `GET https://www.googleapis.com/youtube/v3/search` | 搜索视频 |
| `GET https://www.googleapis.com/youtube/v3/videos` | 获取视频统计 |
| `https://www.youtube.com/feeds/videos.xml?channel_id={id}` | 频道RSS（无需API Key） |

### 监控频道列表（修改为你关注的频道）

| # | 频道名 | Channel ID | 定位 |
|---|--------|-----------|------|
| 1 | Two Minute Papers | `UCbfYPyITQ-7l4igoXvnA2YQ` | AI论文可视化 |
| 2 | 3Blue1Brown | `UCYO_jab_esuFRV4b17AJtAw` | 数学/AI基础 |
| 3 | Andrej Karpathy | `UCBJycsmduvYEL93R-iSVigw` | 前Tesla AI总监 |
| 4 | Yannic Kilcher | `UCszcsfirH3-pxOwNq9ZfWuw` | AI论文精讲 |
| 5 | Sam Altman | `UCsj1tFyC-zLxczga8-ykXhg` | OpenAI CEO |
| 6 | Lex Fridman | `UCSHZKyawb77ixADGs-WSRog` | 深度AI访谈 |
| 7 | Matt Wolfe | @mattwolffe | AI新闻/工具聚合 |
| 8 | Emergent Mind | @EmergentMind | AI论文速览 |
| ... | **添加你关注的频道...** | | |

### 视频筛选规则

- 热门视频: 播放量 > 200,000
- 博主更新: 仅24小时内
- 板块标签: 热点视频→`YouTube热点`, 博主更新→`油管博主`

---

## D. arXiv 论文推荐

- **默认模式**：从当日信息提取关键词→查arXiv CS.AI近7天论文→LLM筛选3篇
- **指定模式**：围绕用户给定主题搜索
- 无需API Key（arXiv为公开API）

---

## E. LLM 配置（多模型支持）

### 支持任意 OpenAI 兼容 API

本系统支持任何提供 OpenAI 兼容 `/chat/completions` 接口的LLM服务。

#### 推荐模型组合

| # | 模型 | Provider | 用途 | 特点 |
|---|------|----------|------|------|
| 1 | **主力模型** (如 MiniMax-M2.7) | 你的选择 | 翻译/分类/筛选（默认） | 质量+速度平衡 |
| 2 | **轻量模型** (如 MiniMax-M2.5) | 你的选择 | 快速判断任务 | 更快更便宜 |
| 3 | **强推理模型** (如 DeepSeek-Chat) | 你的选择 | 长文反思生成 | 长文本能力强 |

#### 配置方式（.env 文件）

```bash
# === LLM 主力模型 ===
LLM_MODEL=MiniMax-M2.7                    # 默认使用的模型名
LLM_BASE_URL=https://api.minimaxi.com/v1   # 主力模型的 API 地址
LLM_API_KEY=sk-your-api-key-here           # 主力模型的 API Key

# === 轻量模型（可选，与主力相同时可省略）===
LIGHT_MODEL=MiniMax-M2.5
LIGHT_BASE_URL=https://api.minimaxi.com/v1
LIGHT_API_KEY=sk-your-light-model-key       # 通常与主力相同

# === 强推理模型（用于反思）===
DEEP_MODEL=DeepSeek-Chat
DEEP_BASE_URL=https://api.deepseek.com
DEEP_API_KEY=sk-your-deep-model-key
```

### 调用参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| **接口格式** | OpenAI兼容 (`/chat/completions`) | 所有模型统一 |
| **Temperature（翻译/分类）** | 0.3 | 低温度保证准确性 |
| **Temperature（反思创作）** | 0.7 | 高温度增加创造性 |
| **Max Tokens** | 4096 / 8192（反思） | 根据任务调整 |
| **Timeout** | 300秒（5分钟） | 反思生成需要足够时间 |
| **重试次数** | 3次 | 指数退避: 10s → 30s → 60s |

### 模型选择策略

| 场景 | 推荐模型 | 理由 |
|------|---------|------|
| 翻译+分类（批量短文本） | 主力模型 | 默认主力，质量稳定 |
| 简单筛选/价值判断 | 轻量模型 | 更快更便宜 |
| 长文反思生成（>2000字） | 强推理模型 | 长文本能力强，不易超时 |
| 所有模型失败 | fallback本地模板 | 降级保底 |

---

## F. 飞书配置

### Webhook 推送（通过 .env 配置）

```bash
# .env 文件中设置
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/你的webhook_id
```

> 🔗 **创建飞书机器人**: [飞书开放平台](https://open.feishu.cn/app) → 创建企业自建应用 → 添加机器人 → 获取 Webhook 地址

### 多维表格存储（可选）

```bash
# .env 文件中设置
FEISHU_APP_TOKEN=你的多维表格App_Token
FEISHU_TABLE_ID=你的数据表Table_ID
FEISHU_APP_ID=你的应用App_ID
FEISHU_APP_SECRET=你的应用App_Secret
```

> 📖 **获取方式**: 打开飞书多维表格 → 右上角 "..." → 更多 → 获取 App Token 和 Table ID
> 应用凭证在飞书开放平台的应用凭据页面获取

### 表格字段结构

创建多维表格时需包含以下字段：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| 标题 | string | 内容标题（中文） |
| 内容 | string | 正文/摘要（中文） |
| 日期 | datetime | 发布时间 |
| 链接 | url/超链接 | 原文链接 |
| 来源 | string | 来源平台/媒体名 |
| 板块 | string | 分类板块 |
| 分类 | string | 三级分类结果 |

---

## G. B站 & 抖音 配置（无需 API Key）

### B站采集配置

| 项目 | 详情 |
|------|------|
| **数据源** | ① 热搜API (`/x/web-interface/wbi/search/square`) + ② 热门视频API (`/x/web-interface/popular`) |
| **每日输出** | AI/科技关键词筛选 TOP N 条（默认3条） |
| **认证要求** | 无需任何key/cookie（官方公开API） |

### 抖音采集配置

| 项目 | 详情 |
|------|------|
| **数据源** | xxapi.cn 抖音热榜 API (`/api/douyinhot`) |
| **每日输出** | AI/科技关键词筛选 TOP N 条（默认3条） |
| **认证要求** | 免费，无需注册/key |

### 关键词过滤配置

两个平台共用以下关键词库进行内容筛选（可在 `scripts/collect.py` 的 `AI_TECH_KEYWORDS` 中自定义）：

```python
AI_TECH_KEYWORDS = [
    "AI", "人工智能", "GPT", "DeepSeek", "ChatGPT", "LLM", "大模型",
    "机器学习", "深度学习", "机器人", "自动驾驶", "芯片", "GPU",
    "NVIDIA", "OpenAI", "Claude", "Gemini", "MCP", "Agent", "智能体",
    "Stable Diffusion", "Midjourney", "DALL-E", "生成式AI", "AIGC",
    # ... 可自行扩展
]
```

---

## H. 输出路径配置

```bash
# .env 文件中设置
OUTPUT_DIR=./output                  # 反思文档等输出目录
BILIBILI_TOP_N=3                     # B站每日推送条数
DOUYIN_TOP_N=3                       # 抖音每日推送条数
YOUTUBE_MIN_VIEWS=200000             # YouTube最低播放量阈值
```

---

## I. 可扩展信息源候选（按推荐优先级排序）

以下为推荐的新增渠道，可根据需要逐步接入：

### Tier 1：强烈推荐（有成熟RSS/API）

| # | 平台 | 类型 | 接入方式 | 信息价值 |
|---|------|------|---------|----------|
| 1 | **Reddit** | 社区论坛 | 官方RSS (`reddit.com/r/artificial/.rss`) | ⭐⭐⭐⭐⭐ |
| 2 | **即刻** | 中文社区 | RSSHub (`rsshub.app/jike/topic/{id}`) | ⭐⭐⭐⭐ |
| 3 | **知乎热榜** | Q&A社区 | RSSHub (`rsshub.app/zhihu/hotlist`) | ⭐⭐⭐⭐ |
| 4 | **Product Hunt** | 产品发现 | 官方RSS | ⭐⭐⭐⭐ |
| 5 | **GitHub Trending** | 开源项目 | RSS | ⭐⭐⭐⭐ |
| 6 | **V2EX** | 技术社区 | RSSHub | ⭐⭐⭐ |
