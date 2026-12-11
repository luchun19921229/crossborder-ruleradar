"""Scout live public V2EX gig opportunities with strict noise filtering and 3-route replies."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import time

import httpx


ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = ROOT / "trial_run_24h" / "live_gigs.json"
OUT_MD = ROOT / "trial_run_24h" / "LIVE_GIG_LEADS.md"

V2EX_ENDPOINTS = [
    ("v2ex_outsourcing", "https://www.v2ex.com/api/topics/show.json?node_name=outsourcing"),
    ("v2ex_jobs", "https://www.v2ex.com/api/topics/show.json?node_name=jobs"),
]

_KEYWORD_WEIGHTS: dict[str, int] = {
    "爬虫": 5,
    "脚本": 5,
    "自动化": 5,
    "excel": 5,
    "csv": 5,
    "对账": 6,
    "监控": 5,
    "shopify": 6,
    "独立站": 6,
    "跨境": 6,
    "python": 4,
    "飞书": 5,
    "企微": 5,
    "微信": 3,
    "计算器": 5,
    "ai": 3,
    "前端": 3,
    "网页": 3,
    "工具": 4,
    "视频": 4,
    "图": 2,
    "外包": 4,
    "兼职": 3,
    "数据": 3,
    "清洗": 5,
    "报表": 4,
}

_EXCLUDE_KEYWORDS = (
    "个人接单",
    "远程接单",
    "承接",
    "求职",
    "找工作",
    "内推",
    "社招",
    "校招",
    "全职",
    "诚聘",
    "急聘",
    "招聘",
    "急招",
    "直推",
    "岗位职责",
    "薪资",
    "月薪",
    "base",
    "团队规模",
    "成熟案例",
    "求研发简历",
    "求简历",
)

_JOBS_WHITELIST = (
    "外包",
    "兼职",
    "私活",
    "开发",
    "定制",
    "求助",
    "预算",
    "长期采购",
    "按次",
    "远程项目",
)

_HR_REGEX = re.compile(r"求.{0,4}简历|\d+k\s*[-~]\s*\d+k", re.IGNORECASE)


def score_gig_topic(
    title: str,
    content: str,
    source_name: str = "v2ex_outsourcing",
) -> tuple[int, list[str], str]:
    """Score a public gig posting for 15-minute Ultra 20x fulfillment fit."""
    hay = f"{title}\n{content}".lower()
    if any(ex in title.lower() for ex in _EXCLUDE_KEYWORDS):
        return -1, [], "跳过(非甲方外包)"
    if any(ex in hay for ex in ("岗位职责", "求研发简历", "求简历", "急招直推", "内推")) or _HR_REGEX.search(hay):
        return -1, [], "跳过(招聘信息)"
    if source_name == "v2ex_jobs" and not any(w in hay for w in _JOBS_WHITELIST):
        return -1, [], "跳过(非外包白名单)"

    matched: list[str] = []
    score = 0
    for kw, weight in _KEYWORD_WEIGHTS.items():
        if kw in hay:
            matched.append(kw)
            score += weight

    if any(k in hay for k in ("对账", "清洗", "excel", "csv", "报表", "计算器")):
        quote = "¥599"
    elif any(k in hay for k in ("监控", "爬虫", "脚本", "飞书", "企微", "自动化")):
        quote = "¥299"
    elif any(k in hay for k in ("视频", "图", "配音")):
        quote = "¥99-¥199"
    elif any(k in hay for k in ("shopify", "独立站", "跨境", "网页", "前端", "工具")):
        quote = "¥399"
    else:
        quote = "¥299-¥599"

    return score, matched, quote


def _clean_text(text: str, max_len: int = 260) -> str:
    collapsed = re.sub(r"\s+", " ", text or "").strip()
    if len(collapsed) > max_len:
        return collapsed[: max_len - 3].rstrip() + "..."
    return collapsed


def _draft_reply(title: str, content: str, quote: str) -> str:
    """Route tailored first-touch outreach scripts across 3 distinct gig archetypes."""
    hay = f"{title}\n{content}".lower()
    short_title = title[:30]
    if any(k in hay for k in ("对账", "清洗", "excel", "csv", "报表", "财务")):
        return (
            f"看到你的需求「{short_title}」，我手头有现成的跨表自动对账与清洗母版脚本（支持缺单/差额标记与差异报告导出）。"
            f"方便发 10 行脱敏表头样本吗？今晚 10 分钟先跑通录个 30 秒运行演示给你验货，逻辑对了再按 {quote} 拍下开工。"
        )
    if any(k in hay for k in ("监控", "爬虫", "脚本", "飞书", "企微", "自动化", "采购")):
        return (
            f"看到你的需求「{short_title}」，我这边现成有网页/公告变化监控与飞书/企微群机器人推送母版。"
            f"你把目标公开链接或核心提取字段发我，今晚先跑通一轮真实抓取 + 推送截图给你看效果，跑通了再按 {quote} 确认开工。"
        )
    return (
        f"看到你的需求「{short_title}」，我手头已有可在线演示的独立站计算器与轻量自动化交互脚手架。"
        f"只需 3 分钟对齐你的输入输出边界，今晚即可先出可交互原型录屏给你验货，确认满意再按 {quote} 成交交付源码。"
    )


def scout_v2ex(timeout: float = 12.0, limit: int = 15) -> list[dict]:
    """Fetch public V2EX outsourcing & jobs nodes, filter HR noise, apply 72h decay, and sort."""
    leads_by_id: dict[str, dict] = {}
    now_ts = int(time.time())
    headers = {"User-Agent": "RuleRadar-GigScout/1.1"}
    with httpx.Client(follow_redirects=True, timeout=timeout, headers=headers) as client:
        for source_name, url in V2EX_ENDPOINTS:
            try:
                resp = client.get(url)
                resp.raise_for_status()
                topics = resp.json()
            except Exception:
                continue

            for topic in topics:
                tid = str(topic.get("id", ""))
                title = str(topic.get("title", "")).strip()
                content = str(topic.get("content", "")).strip()
                if not tid or not title:
                    continue
                score, matched, quote = score_gig_topic(title, content, source_name=source_name)
                if score < 0:
                    continue
                created_ts = int(topic.get("created") or 0)
                stale_over_72h = bool(created_ts and (now_ts - created_ts) > 72 * 3600)
                if stale_over_72h:
                    score -= 12

                created_iso = (
                    datetime.fromtimestamp(created_ts, tz=timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M")
                    if created_ts
                    else ""
                )
                leads_by_id[tid] = {
                    "id": tid,
                    "source": source_name,
                    "title": title,
                    "url": str(topic.get("url", f"https://www.v2ex.com/t/{tid}")),
                    "created_at": created_iso,
                    "created_ts": created_ts,
                    "stale_over_72h": stale_over_72h,
                    "replies": int(topic.get("replies") or 0),
                    "score": score,
                    "matched_keywords": matched,
                    "suggested_quote": quote,
                    "preview": _clean_text(content, 240),
                    "draft_reply": _draft_reply(title, content, quote),
                }

    ranked = sorted(
        leads_by_id.values(),
        key=lambda x: (-x["score"], -x["created_ts"]),
    )
    return ranked[:limit]


def write_leads_artifacts(leads: list[dict]) -> None:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(leads, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    now_str = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M %Z")
    lines = [
        f"# 实时公开外包/兼职线索雷达 ({now_str})",
        "",
        f"> 本轮共扫描 V2EX `/go/outsourcing` 与 `/go/jobs`（已启用白名单、HR 黑名单与 72 小时时效降权），筛选出 **{len(leads)}** 条纯正需求线索。",
        "",
        "## 📌 每日午休闲鱼 / 跨境微信群必搜 5 组高意向长尾词",
        "- `求 亚马逊对账` / `求 FBA利润表`（命中即甩 [excel_reconcile_starter.py] 差异报告截图，报价 **¥399–¥599**）",
        "- `急求 竞品价格监控` / `网页变动提醒`（命中即甩 [price_monitor_starter.py] 推送演示，报价 **¥299**）",
        "- `求 独立站白底图 透明抠图`（10分钟 Nano Banana 3 出 3 张套，报价 **¥69–¥129**）",
        "- `求 TikTok 英文产品短视频` / `英文配音`（15分钟 Flow + Gemini 3.8 TTS 出片，报价 **¥99–¥169**）",
        "- `Shopify Stripe 对账 卡单` / `手续费计算`（直接丢 `dist/calculator.html` 算账截图切入定制）",
        "",
        "---",
        "",
    ]
    for idx, lead in enumerate(leads, 1):
        kws = "、".join(lead["matched_keywords"]) or "通用外包"
        stale_badge = " · ⚠️ 超72h旧帖" if lead.get("stale_over_72h") else " · 🔥 72h内新帖"
        lines.extend(
            [
                f"### {idx}. [{lead['source']}] {lead['title']}（匹配分：{lead['score']} · 建议报价：{lead['suggested_quote']}{stale_badge}）",
                f"- **链接**：{lead['url']}",
                f"- **发布时间**：{lead['created_at']} | **当前回复数**：{lead['replies']} | **命中词**：{kws}",
                f"- **需求摘要**：{lead['preview'] or '无正文'}",
                f"- **分场景破冰话术（复制即发）**：`{lead['draft_reply']}`",
                "",
            ]
        )

    OUT_MD.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def main() -> int:
    leads = scout_v2ex()
    write_leads_artifacts(leads)
    matched_cnt = sum(1 for item in leads if item["score"] > 0)
    print(f"Scouted {len(leads)} filtered V2EX topics ({matched_cnt} positive-score) -> {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
