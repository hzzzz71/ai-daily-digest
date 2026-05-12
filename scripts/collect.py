#!/usr/bin/env python3
"""
AI Daily Digest - 主采集脚本
用于手动触发或调试采集流程。日常使用由WorkBuddy Skill自动调度。

用法:
  python scripts/collect.py              # 全量采集（默认）
  python scripts/collect.py --news       # 仅新闻/RSS源
  python scripts/collect.py --xiaohongshu # 仅小红书
  python scripts/collect.py --youtube    # 仅YouTube
  python scripts/collect.py --bilibili   # 仅B站
  python scripts/collect.py --douyin     # 仅抖音热榜
  python scripts/collect.py --dry-run     # 试运行，不写入飞书不推送

依赖: requests, feedparser, python-dateutil
安装: pip install requests feedparser python-dateutil

配置: 复制 .env.example 为 .env 并填入你的凭证
"""

import json
import time
import random
import sys
import os
import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path

# ============================================================
# 加载 .env 文件
# ============================================================

def load_env(env_file=None):
    """从 .env 文件加载环境变量"""
    if env_file is None:
        # 查找 .env 文件：当前目录 → 上级目录 → 脚本目录
        for candidate in [
            Path.cwd() / ".env",
            Path(__file__).parent.parent / ".env",
            Path(__file__).resolve().parent.parent / ".env",
        ]:
            if candidate.exists():
                env_file = str(candidate)
                break

    if env_file and os.path.exists(env_file):
        with open(env_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, _, value = line.partition("=")
                    key = key.strip()
                    value = value.strip().strip("'\"")
                    if key not in os.environ:  # 不覆盖已有的环境变量
                        os.environ[key] = value
        return env_file
    return None


# 启动时加载 .env
_env_file = load_env()

# Windows GBK 编码修复（emoji输出需要UTF-8）
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

try:
    import requests
except ImportError:
    print("❌ 缺少依赖: pip install requests")
    sys.exit(1)

try:
    import feedparser
except ImportError:
    print("❌ 缺少依赖: pip install feedparser")
    sys.exit(1)

# ============================================================
# 配置区 — 全部从环境变量读取，无硬编码密钥！
# ============================================================

RSSHUB_BASE = os.environ.get("RSSHUB_BASE", "https://rsshub.app")
USER_AGENT = os.environ.get("USER_AGENT", "Mozilla/5.0 (compatible; Feedly/1.0; +https://feedly.com)")
REQUEST_TIMEOUT = int(os.environ.get("REQUEST_TIMEOUT", "15"))
XHS_DELAY_MIN = float(os.environ.get("XHS_DELAY_MIN", "5"))
XHS_DELAY_MAX = float(os.environ.get("XHS_DELAY_MAX", "8"))
XHS_CONSECUTIVE_FAIL_THRESHOLD = int(os.environ.get("XHS_CONSECUTIVE_FAIL_THRESHOLD", "2"))

# --- 飞书配置 ---
FEISHU_WEBHOOK = os.environ.get("FEISHU_WEBHOOK_URL", "")
FEISHU_APP_TOKEN = os.environ.get("FEISHU_APP_TOKEN", "")
FEISHU_TABLE_ID = os.environ.get("FEISHU_TABLE_ID", "")

# --- LLM 多模型配置 ---
LLM_PROVIDERS = {}

def _setup_llm_providers():
    """从环境变量初始化LLM提供商配置"""
    global LLM_PROVIDERS

    # 主力模型（必填）
    llm_base_url = os.environ.get("LLM_BASE_URL", "")
    llm_api_key = os.environ.get("LLM_API_KEY", "")
    llm_model_name = os.environ.get("LLM_MODEL", "")

    if llm_base_url and llm_api_key and llm_model_name:
        LLM_PROVIDERS[llm_model_name] = {
            "base_url": llm_base_url,
            "api_key": llm_api_key,
        }

    # 轻量模型（可选）
    light_model = os.environ.get("LIGHT_MODEL", "")
    light_base_url = os.environ.get("LIGHT_BASE_URL", "")
    light_api_key = os.environ.get("LIGHT_API_KEY", "")
    if light_model and light_base_url and light_api_key:
        LLM_PROVIDERS[light_model] = {
            "base_url": light_base_url,
            "api_key": light_api_key,
        }

    # 强推理模型（可选，用于反思）
    deep_model = os.environ.get("DEEP_MODEL", "")
    deep_base_url = os.environ.get("DEEP_BASE_URL", "")
    deep_api_key = os.environ.get("DEEP_API_KEY", "")
    if deep_model and deep_base_url and deep_api_key:
        LLM_PROVIDERS[deep_model] = {
            "base_url": deep_base_url,
            "api_key": deep_api_key,
        }

_setup_llm_providers()

DEFAULT_MODEL = os.environ.get("LLM_MODEL", "")
LLM_TIMEOUT = int(os.environ.get("LLM_TIMEOUT", "300"))       # 5分钟超时
LLM_MAX_RETRIES = int(os.environ.get("LLM_MAX_RETRIES", "3"))  # 3次重试

# --- 小红书博主列表（从环境变量或默认值）---
_XHS_USERS_ENV = os.environ.get("XIAOHONGSHU_USERS", "")
XIAOHONGSHU_USERS = (
    [u.strip() for u in _XHS_USERS_ENV.split(",") if u.strip()]
    if _XHS_USERS_ENV
    else []
)
# 默认博主列表（用户应在 .env 或 channels.md 中自定义）
if not XIAOHONGSHU_USERS:
    XIAOHONGSHU_USERS = [
        "博主A",   # ← 替换为你想追踪的小红书博主
        "博主B",
        "博主C",
    ]

# --- YouTube 频道列表 ---
_YT_CHANNELS_ENV = os.environ.get("YOUTUBE_CHANNELS", "")
YOUTUBE_CHANNELS = (
    [c.strip() for c in _YT_CHANNELS_ENV.split(",") if c.strip()]
    if _YT_CHANNELS_ENV
    else []
)
if not YOUTUBE_CHANNELS:
    YOUTUBE_CHANNELS = [
        # 示例频道（请替换为你关注的频道ID）
        "UCbfYPyITQ-7l4igoXvnA2YQ",   # Two Minute Papers
        "UCYO_jab_esuFRV4b17AJtAw",   # 3Blue1Brown
        "UCBJycsmduvYEL93R-iSVigw",   # Andrej Karpathy
    ]

# --- 新闻/博客 RSS 源 ---
NEWS_RSS_SOURCES = {
    "The Verge AI": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
    "TechCrunch AI": "https://techcrunch.com/category/artificial-intelligence/feed/",
    "Ars Technica": "https://feeds.arstechnica.com/arstechnica/index",
    "Reuters Tech": "https://www.reuters.com/rssFeed/technologyNews",
    "BBC Tech": "https://feeds.bbci.co.uk/news/technology/rss.xml",
    "TLDR AI": "https://tldr.tech/api/rss/ai",
    "Hacker News": "https://hnrss.org/frontpage?points=100",
    "Hugging Face": "https://huggingface.co/blog/feed",
    "OpenAI Blog": "https://openai.com/blog/rss.xml",
    "The Rundown AI": "https://rss.beehiiv.com/feeds/2R3C6Bt5wj.xml",
}

# --- B站 / 抖音 ---
BILIBILI_TOP_N = int(os.environ.get("BILIBILI_TOP_N", "3"))
DOUYIN_TOP_N = int(os.environ.get("DOUYIN_TOP_N", "3"))
YOUTUBE_MIN_VIEWS = int(os.environ.get("YOUTUBE_MIN_VIEWS", "200000"))

# --- 输出目录 ---
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "./output")

# --- AI/科技关键词库 ---
AI_TECH_KEYWORDS = [
    "AI", "人工智能", "GPT", "DeepSeek", "ChatGPT", "LLM", "大模型", "机器学习", "深度学习",
    "机器人", "robot", "自动驾驶", "芯片", "GPU", "NVIDIA", "OpenAI", "Claude", "Gemini",
    "MCP", "Agent", "智能体", "RAG", "知识图谱", "Neural", "神经网络", "Transformer",
    "Stable Diffusion", "Midjourney", "DALL-E", "生成式AI", "AIGC", "Sora", "Kimi",
    "豆包", "通义千问", "文心一言", "智谱", "月之暗面", "字节跳动", "算法",
    "编程", "代码", "开源", "Python", "前端", "后端", "全栈", "框架",
    "科技", "数码", "新品", "发布", "评测", "教程",
]


# ============================================================
# 采集函数
# ============================================================

def fetch_rss(url, source_name=""):
    """获取并解析RSS/Atom feed，返回24小时内的条目"""
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=REQUEST_TIMEOUT,
        )
        resp.raise_for_status()
        feed = feedparser.parse(resp.content)

        cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
        results = []
        for entry in feed.entries:
            pub_date = None
            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                pub_date = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
            elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                pub_date = datetime(*entry.updated_parsed[:6], tzinfo=timezone.utc)

            if pub_date and pub_date >= cutoff:
                results.append({
                    "title": getattr(entry, 'title', ''),
                    "content": getattr(entry, 'content', [{}])[0].get('value', '') if hasattr(entry, 'content') else getattr(entry, 'summary', ''),
                    "content_snippet": getattr(entry, 'summary', '')[:500],
                    "link": getattr(entry, 'link', ''),
                    "date": pub_date.isoformat() if pub_date else '',
                    "author": getattr(entry, 'author', source_name),
                    "source": source_name,
                })

        return results
    except Exception as e:
        print(f"  ⚠️ {source_name} 获取失败: {e}")
        return []


def collect_xiaohongshu():
    """采集小红书博主笔记（串行+限流保护）"""
    if not XIAOHONGSHU_USERS or XIAOHONGSHU_USERS == ["博主A", "博主B", "博主C"]:
        print("\n📕 小红书: ⚠️ 未配置博主列表，请在 .env 中设置 XIAOHONGSHU_USERS")
        return []

    print(f"\n📕 开始采集小红书 ({len(XIAOHONGSHU_USERS)} 个博主)...")

    all_results = []
    consecutive_fails = 0

    for i, user_id in enumerate(XIAOHONGSHU_USERS):
        url = f"{RSSHUB_BASE}/xiaohongshu/user/profile/{user_id}"
        print(f"  [{i+1}/{len(XIAOHONGSHU_USERS)}] 采集 @{user_id} ...")

        results = fetch_rss(url, f"小红书@{user_id}")

        if results:
            all_results.extend(results)
            consecutive_fails = 0
            print(f"    ✅ 获取 {len(results)} 条")
        else:
            consecutive_fails += 1
            print(f"    ❌ 无数据或失败 (连续失败: {consecutive_fails})")

            if consecutive_fails >= XHS_CONSECUTIVE_FAIL_THRESHOLD:
                print(f"  ⚠️ 连续{XHS_CONSECUTIVE_FAIL_THRESHOLD}次失败，中止剩余小红书采集")
                break

        # 限流延迟
        if i < len(XIAOHONGSHU_USERS) - 1:
            delay = random.uniform(XHS_DELAY_MIN, XHS_DELAY_MAX)
            print(f"    ⏳ 等待 {delay:.1f}s...")
            time.sleep(delay)

    print(f"  📕 小红书共采集 {len(all_results)} 条")
    return all_results


def collect_news_rss():
    """批量采集新闻/RSS源"""
    print(f"\n📰 开始采集新闻/RSS ({len(NEWS_RSS_SOURCES)} 个源)...")

    all_results = []
    for name, url in NEWS_RSS_SOURCES.items():
        print(f"  📡 {name} ...")
        results = fetch_rss(url, name)
        if results:
            all_results.extend(results)
            print(f"    ✅ {len(results)} 条")

    print(f"  📰 新闻/RSS共采集 {len(all_results)} 条")
    return all_results


def collect_youtube(api_key=""):
    """采集YouTube数据（需要API Key）"""
    if not api_key:
        print("\n▶️ YouTube: ⚠️ 未提供API Key，跳过（在 .env 中设置 YOUTUBE_API_KEY）")
        return []

    print(f"\n▶️ 开始采集YouTube ({len(YOUTUBE_CHANNELS)} 个频道)...")

    all_videos = []
    cutoff = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()

    for channel_id in YOUTUBE_CHANNELS:
        rss_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
        results = fetch_rss(rss_url, f"YouTube@{channel_id}")
        all_videos.extend(results)

    print(f"  ▶️ YouTube共采集 {len(all_videos)} 条视频")
    return all_videos


def fetch_bilibili():
    """采集B站数据：热搜 + 热门视频，AI/科技筛选TOP N条"""
    print(f"\n📺 开始采集B站 (筛选TOP {BILIBILI_TOP_N} 条)...")

    all_items = []
    headers = {"User-Agent": USER_AGENT}
    now_iso = datetime.now(timezone.utc).isoformat()

    # 1️⃣ B站热搜 (20个热搜词)
    try:
        resp = requests.get(
            "https://api.bilibili.com/x/web-interface/wbi/search/square?limit=20",
            headers=headers, timeout=REQUEST_TIMEOUT,
        )
        if resp.status_code == 200:
            data = resp.json()
            trend_list = data.get("data", {}).get("trending", {}).get("list", [])
            for t in trend_list:
                keyword = t.get("show_name") or t.get("keyword", "")
                all_items.append({
                    "title": f"[热搜] {keyword}",
                    "content": "",
                    "content_snippet": "",
                    "link": t.get("uri", "") or f"https://search.bilibili.com/all?keyword={keyword}",
                    "date": now_iso,
                    "author": "B站热搜",
                    "source": "B站热搜",
                })
            print(f"  🔥 热搜: {len(trend_list)} 条")
    except Exception as e:
        print(f"  ⚠️ B站热搜获取失败: {e}")

    # 2️⃣ B站热门视频（综合）
    try:
        resp = requests.get(
            "https://api.bilibili.com/x/web-interface/popular?ps=20",
            headers=headers, timeout=REQUEST_TIMEOUT,
        )
        if resp.status_code == 200:
            data = resp.json()
            video_list = data.get("data", {}).get("list", [])
            for v in video_list:
                title = v.get("title", "")
                owner = v.get("owner", {})
                author = owner.get("name", "")
                stat = v.get("stat", {})
                views = stat.get("view", 0)
                likes = stat.get("like", 0)
                bvid = v.get("bvid", "")
                desc = v.get("description", "")[:200]

                def fmt_num(n):
                    if n >= 1e8: return f"{n/1e8:.1f}亿"
                    elif n >= 1e4: return f"{n/1e4:.0f}万"
                    return str(n)

                all_items.append({
                    "title": title,
                    "content": desc,
                    "content_snippet": desc,
                    "link": f"https://www.bilibili.com/video/{bvid}" if bvid else "",
                    "date": now_iso,
                    "author": f"@{author}",
                    "source": "B站热门",
                    "_meta_views": views,
                    "_meta_likes": likes,
                    "_meta_stats_str": f"播放:{fmt_num(views)} 赞:{fmt_num(likes)}",
                })
            print(f"  🎬 热门视频: {len(video_list)} 条")
    except Exception as e:
        print(f"  ⚠️ B站热门视频获取失败: {e}")

    print(f"  📺 B站原始采集: {len(all_items)} 条")

    # 3️⃣ AI/科技关键词筛选 + TOP N
    filtered = _filter_ai_tech(all_items)
    filtered.sort(key=lambda x: x.get("_meta_views", 0) or 0, reverse=True)
    selected = filtered[:BILIBILI_TOP_N]

    for item in selected:
        item.pop("_meta_views", None)
        item.pop("_meta_likes", None)
        stats = item.pop("_meta_stats_str", "")
        if stats and not item["content_snippet"]:
            item["content_snippet"] = stats

    print(f"  ✅ 筛选后选中: {len(selected)} 条 (关键词匹配: {len(filtered)})")
    for s in selected:
        print(f"     - [{s['source']}] {s['title'][:50]}")

    return selected


def fetch_douyin():
    """采集抖音热榜，AI/科技筛选TOP N条"""
    print(f"\n🎵 开始采集抖音热榜 (筛选TOP {DOUYIN_TOP_N} 条)...")

    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
        "Referer": "https://xxapi.cn/",
    }
    all_items = []
    now_iso = datetime.now(timezone.utc).isoformat()

    try:
        resp = requests.get(
            "https://v2.xxapi.cn/api/douyinhot",
            headers=headers, timeout=REQUEST_TIMEOUT,
        )
        if resp.status_code == 200:
            data = resp.json()
            hot_list = data.get("data", [])

            for h in hot_list:
                word = h.get("word", "") or h.get("title", "")
                hot_value = h.get("hot_value", 0) or h.get("HotValue", 0) or 0

                all_items.append({
                    "title": word,
                    "content": "",
                    "content_snippet": f"热度: {hot_value:,}" if hot_value else "",
                    "link": f"https://www.douyin.com/search/{word}",
                    "date": now_iso,
                    "author": "抖音热榜",
                    "source": "抖音热榜",
                    "_meta_hot": hot_value,
                })

            print(f"  🔥 抖音原始采集: {len(hot_list)} 条")
    except Exception as e:
        print(f"  ⚠️ 抖音热榜获取失败: {e}")
        return []

    # AI/科技关键词筛选 + TOP N
    filtered = _filter_ai_tech(all_items)
    filtered.sort(key=lambda x: x.get("_meta_hot", 0) or 0, reverse=True)
    selected = filtered[:DOUYIN_TOP_N]

    for item in selected:
        item.pop("_meta_hot", None)

    print(f"  ✅ 筛选后选中: {len(selected)} 条 (关键词匹配: {len(filtered)})")
    for s in selected:
        print(f"     - [{s['source']}] {s['title'][:50]} {s['content_snippet']}")

    return selected


def _filter_ai_tech(items):
    """用AI/科技关键词过滤条目，返回匹配的列表"""
    matched = []
    for item in items:
        text = (item.get("title", "") + " " + item.get("content_snippet", "")).lower()
        for kw in AI_TECH_KEYWORDS:
            if kw.lower() in text:
                matched.append(item)
                break
    return matched


def call_llm(messages, temperature=0.3, model=None):
    """调用LLM API（支持多模型 + 重试机制）

    Args:
        messages: OpenAI格式的messages列表
        temperature: 温度参数
        model: 指定模型名，默认使用DEFAULT_MODEL
    """
    if not model:
        model = DEFAULT_MODEL

    if not model:
        print("  ❌ 未配置默认LLM模型，请在 .env 中设置 LLM_MODEL / LLM_BASE_URL / LLM_API_KEY")
        return None

    if model not in LLM_PROVIDERS:
        print(f"  ❌ 未知模型: {model}")
        return None

    provider = LLM_PROVIDERS[model]
    api_key = provider["api_key"]
    base_url = provider["base_url"]

    if not api_key:
        print(f"  ⚠️ {model} API Key未设置")
        return None

    # 重试循环（指数退避）
    for attempt in range(LLM_MAX_RETRIES):
        try:
            resp = requests.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "messages": messages,
                    "temperature": temperature,
                },
                timeout=LLM_TIMEOUT,
            )
            resp.raise_for_status()
            data = resp.json()
            content = data["choices"][0]["message"]["content"]

            # 清理可能的think标签
            if "<|thinking_begin|>" in content:
                import re
                content = re.sub(r"<\|thinking_begin\|>.*?<\|thinking_end\|>", "", content, flags=re.DOTALL).strip()

            return content
        except Exception as e:
            wait_time = (attempt + 1) * 10  # 10s, 20s, 30s
            print(f"  ⚠️ {model} 调用失败(第{attempt+1}次): {e} → {wait_time}s后重试...")
            if attempt < LLM_MAX_RETRIES - 1:
                time.sleep(wait_time)

    print(f"  ❌ {model} 经过{LLM_MAX_RETRIES}次重试后仍然失败")
    return None


call_minimax = call_llm  # 向后兼容别名


def send_feishu_webhook(markdown_text):
    """发送消息到飞书群"""
    if not FEISHU_WEBHOOK:
        print("  ⚠️ 飞书Webhook URL未配置，跳过推送（在 .env 中设置 FEISHU_WEBHOOK_URL）")
        return

    payload = {
        "msg_type": "interactive",
        "card": {
            "elements": [{
                "tag": "markdown",
                "content": markdown_text
            }]
        }
    }
    try:
        resp = requests.post(
            FEISHU_WEBHOOK,
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=10,
        )
        if resp.status_code == 200:
            print("  ✅ 飞书推送成功")
        else:
            print(f"  ❌ 飞书推送失败: {resp.status_code} {resp.text}")
    except Exception as e:
        print(f"  ❌ 飞书推送异常: {e}")


# ============================================================
# 主入口
# ============================================================

def main():
    parser = argparse.ArgumentParser(description="AI Daily Digest 采集器")
    parser.add_argument("--news", action="store_true", help="仅采集新闻/RSS")
    parser.add_argument("--xiaohongshu", action="store_true", help="仅采集小红书")
    parser.add_argument("--youtube", action="store_true", help="仅采集YouTube")
    parser.add_argument("--bilibili", action="store_true", help="仅采集B站")
    parser.add_argument("--douyin", action="store_true", help="仅采集抖音热榜")
    parser.add_argument("--dry-run", action="store_true", help="试运行，不写入飞书不推送")
    args = parser.parse_args()

    print("=" * 50)
    print(f"🤖 AI Daily Digest 采集器 v2.0 (开源版)")
    print(f"⏰ 启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    if _env_file:
        print(f"📁 配置文件: {_env_file}")
    else:
        print(f"⚠️ 未找到 .env 文件，使用默认配置")
    print("=" * 50)

    # 配置检查
    if not DEFAULT_MODEL:
        print("\n⚠️ 未检测到 LLM 配置，LLM相关功能将不可用")
        print("   请创建 .env 文件并设置 LLM_MODEL / LLM_BASE_URL / LLM_API_KEY\n")

    all_data = []

    # 按参数决定执行哪些模块
    run_all = not any([args.news, args.xiaohongshu, args.youtube, args.bilibili, args.douyin])

    if args.news or run_all:
        all_data.extend(collect_news_rss())

    if args.xiaohongshu or run_all:
        all_data.extend(collect_xiaohongshu())

    if args.youtube or run_all:
        api_key = os.environ.get("YOUTUBE_API_KEY", "")
        all_data.extend(collect_youtube(api_key))

    if args.bilibili or run_all:
        all_data.extend(fetch_bilibili())

    if args.douyin or run_all:
        all_data.extend(fetch_douyin())

    print(f"\n{'='*50}")
    print(f"📊 采集完成！总计 {len(all_data)} 条原始数据")
    print(f"{'='*50}")

    if args.dry_run:
        print("\n🔇 Dry-run模式：不写入飞书、不推送")
        print("\n📋 数据预览（前5条）:")
        for item in all_data[:5]:
            print(f"  - [{item.get('source','?')}] {item.get('title','?')[:60]}")

    return all_data


if __name__ == "__main__":
    main()
