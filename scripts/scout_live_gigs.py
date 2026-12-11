"""Strict signal-only V2EX /go/outsourcing scanner (zero HR spam, zero auto-pitched replies)."""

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

V2EX_OUTSOURCING_URL = "https://www.v2ex.com/api/topics/show.json?node_name=outsourcing"

# ASCII keywords require strict word boundaries so "ai" never matches "gmail" or "detail".
_REGEX_WEIGHTS: list[tuple[re.Pattern[str], str, int]] = [
    (re.compile(r"\bshopify\b", re.I), "shopify", 6),
    (re.compile(r"\bstripe\b", re.I), "stripe", 6),
    (re.compile(r"\bpaypal\b", re.I), "paypal", 6),
    (re.compile(r"\bwoocommerce\b", re.I), "woocommerce", 6),
    (re.compile(r"\bpython\b", re.I), "python", 4),
    (re.compile(r"\bcsv\b", re.I), "csv", 5),
    (re.compile(r"\bexcel\b", re.I), "excel", 5),
    (re.compile(r"跨境"), "跨境", 6),
    (re.compile(r"独立站"), "独立站", 6),
    (re.compile(r"对账"), "对账", 6),
    (re.compile(r"清洗"), "清洗", 5),
    (re.compile(r"报表"), "报表", 4),
    (re.compile(r"爬虫"), "爬虫", 5),
    (re.compile(r"监控"), "监控", 5),
    (re.compile(r"脚本"), "脚本", 5),
    (re.compile(r"自动化"), "自动化", 5),
    (re.compile(r"飞书"), "飞书", 5),
    (re.compile(r"企微|企业微信"), "企微", 5),
    (re.compile(r"计算器"), "计算器", 5),
]

_HR_OR_SPAM_KEYWORDS = (
    # Recruiting & headhunters
    "招聘",
    "诚聘",
    "急聘",
    "急招",
    "社招",
    "校招",
    "全职",
    "内推",
    "直推",
    "岗位职责",
    "工作内容",
    "意向岗位",
    "职位描述",
    "简历",
    "年薪",
    "月薪",
    "薪资",
    "五险一金",
    "猎头",
    "量化私募",
    # Competitor self-ads
    "个人接单",
    "远程接单",
    "承接",
    "接私活",
    "成熟案例",
    # Grey-market / ToS violations
    "号池",
    "中转站",
    "刷单",
    "外挂",
    "破解",
    "博彩",
    "灰产",
    "代实名",
    "卖号",
    # Heavy enterprise tenders / multi-month systems
    "一体化平台",
    "政企",
    "招投标",
    "rl 环境",
    "强化学习",
    "长期采购",
    "大数据平台",
)

_BLOCK_PATTERNS = (
    re.compile(r"\bbase\b", re.I),
    re.compile(r"\bgis\b", re.I),
    re.compile(r"求.{0,4}简历", re.I),
    re.compile(r"\d+k\s*[-~]\s*\d+k", re.I),
    re.compile(r"\d+\s*[-~]\s*\d+w", re.I),
)


def score_gig_topic(
    title: str,
    content: str,
    *,
    created_ts: int = 0,
    now_ts: int | None = None,
) -> tuple[int, list[str], str]:
    """Score a V2EX outsourcing topic strictly; return score < 6 if disqualified or >72h stale."""
    ref_now = now_ts if now_ts is not None else int(time.time())
    if created_ts and (ref_now - created_ts) > 72 * 3600:
        return -1, [], "跳过(超72h旧帖)"

    hay = f"{title}\n{content}".lower()

    if any(ex in hay for ex in _HR_OR_SPAM_KEYWORDS):
        return -1, [], "跳过(非目标轻量化外包)"
    if any(pat.search(hay) for pat in _BLOCK_PATTERNS):
        return -1, [], "跳过(招聘或重型标书)"

    matched: list[str] = []
    score = 0
    for pat, label, weight in _REGEX_WEIGHTS:
        if pat.search(hay):
            matched.append(label)
            score += weight

    if score < 6:
        return -1, matched, "跳过(低匹配)"

    if any(k in matched for k in ("对账", "清洗", "excel", "csv", "报表", "计算器")):
        fit = "匹配对账/计算器模板 (¥599档)"
    elif any(k in matched for k in ("监控", "爬虫", "脚本", "飞书", "企微", "自动化")):
        fit = "匹配监控/告警模板 (¥299档)"
    else:
        fit = "需人工阅读原文评估 (¥299-¥599)"

    return score, matched, fit


def _clean_text(text: str, max_len: int = 240) -> str:
    collapsed = re.sub(r"\s+", " ", text or "").strip()
    if len(collapsed) > max_len:
        return collapsed[: max_len - 3].rstrip() + "..."
    return collapsed


def scout_v2ex(timeout: float = 12.0, limit: int = 10) -> tuple[list[dict], bool]:
    """Fetch public V2EX /go/outsourcing topics, strictly filter noise, return (leads, fetch_ok)."""
    headers = {"User-Agent": "RuleRadar-GigScout/2.0"}
    try:
        with httpx.Client(follow_redirects=True, timeout=timeout, headers=headers) as client:
            resp = client.get(V2EX_OUTSOURCING_URL)
            resp.raise_for_status()
            topics = resp.json()
    except Exception:
        return [], False

    if not isinstance(topics, list):
        return [], False

    now_ts = int(time.time())
    leads_by_id: dict[str, dict] = {}
    for topic in topics:
        tid = str(topic.get("id", ""))
        title = str(topic.get("title", "")).strip()
        content = str(topic.get("content", "")).strip()
        if not tid or not title:
            continue
        created_ts = int(topic.get("created") or 0)
        score, matched, fit_label = score_gig_topic(
            title, content, created_ts=created_ts, now_ts=now_ts
        )
        if score < 6:
            continue

        created_iso = (
            datetime.fromtimestamp(created_ts, tz=timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M")
            if created_ts
            else ""
        )
        leads_by_id[tid] = {
            "id": tid,
            "source": "v2ex_outsourcing",
            "title": title,
            "url": str(topic.get("url", f"https://www.v2ex.com/t/{tid}")),
            "created_at": created_iso,
            "created_ts": created_ts,
            "replies": int(topic.get("replies") or 0),
            "score": score,
            "matched_keywords": matched,
            "fit_label": fit_label,
            "preview": _clean_text(content, 240),
        }

    ranked = sorted(
        leads_by_id.values(),
        key=lambda x: (-x["score"], -x["created_ts"]),
    )
    return ranked[:limit], True


def write_leads_artifacts(leads: list[dict], fetch_ok: bool = True) -> None:
    """Write strictly filtered facts-only V2EX leads JSON and Markdown."""
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(leads, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    now_str = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M %Z")
    lines = [
        f"# V2EX 轻量化外包信号雷达 ({now_str})",
        "",
        "> 仅扫描 `/go/outsourcing`，已屏蔽全职招聘、同业广告、重型政企标书、违规灰产与超 72h 旧帖；"
        "不自动生成套话话术，命中后请先点开原文链接人工核实再沟通。",
        "",
    ]
    if not fetch_ok:
        lines.append("⚠️ 本轮未能连通 V2EX API（网络超时或限流），请稍后再试。")
    elif not leads:
        lines.append("本轮 0 条高匹配轻量急单，请勿浪费时间刷 V2EX，优先去跨境卖家群或闲鱼跟进真实需求。")
    else:
        for idx, lead in enumerate(leads, 1):
            kws = "、".join(lead["matched_keywords"])
            lines.extend(
                [
                    f"### {idx}. {lead['title']}（匹配分：{lead['score']} · {lead['fit_label']}）",
                    f"- **链接**：{lead['url']}",
                    f"- **发布时间**：{lead['created_at']} | **当前回复**：{lead['replies']} | **命中词**：{kws}",
                    f"- **原文摘要**：{lead['preview'] or '无正文'}",
                    "",
                ]
            )

    OUT_MD.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def main() -> int:
    leads, fetch_ok = scout_v2ex()
    write_leads_artifacts(leads, fetch_ok=fetch_ok)
    print(f"V2EX fetch_ok={fetch_ok}, qualified_leads={len(leads)} -> {OUT_MD}")
    return 0 if fetch_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
