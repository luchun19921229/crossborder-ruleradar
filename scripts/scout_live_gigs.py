"""Scout live public V2EX gig opportunities and rank fast-turnaround leads."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import re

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


_EXCLUDE_TITLE_KEYWORDS = (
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
)


def score_gig_topic(title: str, content: str) -> tuple[int, list[str], str]:
    """Score a public gig posting for 15-minute Ultra 20x fulfillment fit."""
    if any(ex in title for ex in _EXCLUDE_TITLE_KEYWORDS):
        return -1, [], "跳过(非甲方外包)"
    hay = f"{title}\n{content}".lower()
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


def _draft_reply(title: str, quote: str) -> str:
    return (
        f"看到你的需求「{title[:32]}」，我手头有现成的自动化母版脚本，"
        f"把你的脱敏字段或样本替换进去 10 分钟就能跑出可运行原型。"
        f"方便发 10 行脱敏样本吗？今晚先跑通录个 30 秒演示视频给你验货，逻辑对了再按 {quote} 拍下开工。"
    )


def scout_v2ex(timeout: float = 12.0, limit: int = 15) -> list[dict]:
    """Fetch public V2EX outsourcing & jobs nodes, score, and sort top leads."""
    leads_by_id: dict[str, dict] = {}
    headers = {"User-Agent": "RuleRadar-GigScout/1.0"}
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
                score, matched, quote = score_gig_topic(title, content)
                if score < 0:
                    continue
                created_ts = int(topic.get("created") or 0)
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
                    "replies": int(topic.get("replies") or 0),
                    "score": score,
                    "matched_keywords": matched,
                    "suggested_quote": quote,
                    "preview": _clean_text(content, 240),
                    "draft_reply": _draft_reply(title, quote),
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
        f"> 本轮共扫描 V2EX `/go/outsourcing` 与 `/go/jobs` 公开接口，筛选出 **{len(leads)}** 条最新线索（按 15 分钟快速交付匹配度排序）。",
        "",
    ]
    for idx, lead in enumerate(leads, 1):
        kws = "、".join(lead["matched_keywords"]) or "通用外包"
        lines.extend(
            [
                f"### {idx}. [{lead['source']}] {lead['title']}（匹配分：{lead['score']} · 建议报价：{lead['suggested_quote']}）",
                f"- **链接**：{lead['url']}",
                f"- **发布时间**：{lead['created_at']} | **当前回复数**：{lead['replies']} | **命中词**：{kws}",
                f"- **需求摘要**：{lead['preview'] or '无正文'}",
                f"- **复制即发首句破冰**：`{lead['draft_reply']}`",
                "",
            ]
        )

    OUT_MD.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def main() -> int:
    leads = scout_v2ex()
    write_leads_artifacts(leads)
    matched_cnt = sum(1 for item in leads if item["score"] > 0)
    print(f"Scouted {len(leads)} live V2EX topics ({matched_cnt} keyword-matched) -> {OUT_MD}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
