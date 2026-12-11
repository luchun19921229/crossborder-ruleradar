"""Dual-engine compliance analyzer: Gemini Interactions API + offline heuristic fallback."""

from __future__ import annotations

import logging
import os
import re
import time

from ruleradar.models import AnalyzedItem, AnalyzerMode, RawFeedItem, RuleImpactCard, SeverityLevel

logger = logging.getLogger(__name__)

DEFAULT_GEMINI_MODEL = "gemini-3.8-flash"
DEFAULT_FALLBACK_MODELS = ("gemini-3.5-flash", "gemini-2.5-flash")

_CRITICAL_KEYWORDS = (
    "breaking",
    "deprecat",
    "remov",
    "sunset",
    "mandatory",
    "must upgrade",
    "security",
    "advisory",
    "vulnerability",
    "cve-",
    "dispute",
    "pci",
    "shutdown",
    "end of life",
)
_WARNING_KEYWORDS = (
    "requir",
    "migrat",
    "checkout",
    "outage",
    "incident",
    "mitigated",
    "tax",
    "vat",
    "tariff",
    "billing",
    "webhook",
    "oauth",
    "rate limit",
    "api version",
    "2026-",
    "2027-",
)

_DATE_PATTERNS = (
    re.compile(r"\b(202[6-9]-\d{2}-\d{2})\b"),
    re.compile(
        r"\b((?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+202[6-9])\b",
        re.IGNORECASE,
    ),
    re.compile(r"\b(Q[1-4]\s+202[6-9])\b", re.IGNORECASE),
)

_ROLE_MAP: dict[str, list[str]] = {
    "Shopify": ["Shopify独立站卖家", "Shopify建站/插件服务商"],
    "Stripe": ["跨境收单与财务", "独立站技术开发"],
    "PayPal": ["跨境收单与财务", "独立站卖家与风控"],
    "WooCommerce": ["WooCommerce独立站卖家", "WordPress技术运维"],
    "WordPress": ["WooCommerce独立站卖家", "WordPress技术运维"],
    "Amazon SP-API": ["Amazon ERP/工具服务商", "Amazon运营与IT团队"],
    "Cloudflare": ["独立站技术开发", "跨境站点安全与运维"],
}


def extract_deadline(text: str) -> str:
    """Extract an explicit deadline or rollout window if present in the source text."""
    for pat in _DATE_PATTERNS:
        m = pat.search(text)
        if m:
            return m.group(1)
    return "立即生效 / 持续关注"


def _infer_tags(platform: str, text_lower: str) -> list[str]:
    tags: list[str] = []
    if any(k in text_lower for k in ("deprecat", "remov", "sunset", "breaking", "api version")):
        tags.append("API变更/废弃")
    if any(k in text_lower for k in ("checkout", "payment", "stripe", "billing", "dispute", "pci")):
        tags.append("结账与支付")
    if any(k in text_lower for k in ("security", "advisory", "vulnerability", "oauth", "auth")):
        tags.append("安全与权限")
    if any(k in text_lower for k in ("tax", "vat", "tariff", "compliance")):
        tags.append("税务合规")
    if any(k in text_lower for k in ("sdk", "release", "v1", "v2", "v3", "v4", "v5", "model")):
        tags.append("SDK/接口更新")
    if not tags:
        tags.append(f"{platform}平台动态")
    return tags[:4]


def analyze_heuristic(item: RawFeedItem) -> RuleImpactCard:
    """Deterministic keyword classifier when GEMINI_API_KEY is unset or unavailable."""
    combined = f"{item.title} {item.summary_raw}"
    lower = combined.lower()

    severity: SeverityLevel = "info"
    if any(k in lower for k in _CRITICAL_KEYWORDS):
        severity = "critical"
    elif any(k in lower for k in _WARNING_KEYWORDS):
        severity = "warning"

    deadline = extract_deadline(combined)
    roles = list(_ROLE_MAP.get(item.platform, ["跨境独立站卖家", "技术服务商"]))
    if "checkout" in lower or "payment" in lower:
        if "跨境收单与财务" not in roles:
            roles.append("跨境收单与财务")

    tags = _infer_tags(item.platform, lower)

    prefix = {"critical": "【高危必查】", "warning": "【重点留意】", "info": "【更新速递】"}[severity]
    short_eng = item.title[:28].rstrip() + ("..." if len(item.title) > 28 else "")
    title_zh = f"{prefix}{item.platform}: {short_eng}"[:40]

    snippet = item.summary_raw[:180].rstrip()
    impact_summary_zh = (
        f"{item.platform} 官方发布了「{item.title}」。"
        f"摘要要点：{snippet}。"
        f"建议相关团队在 {deadline} 前核对自身店铺、插件或接口调用是否受该变更波及。"
    )

    steps = [
        f"点击上方官方原文链接，核对「{item.title}」的适用版本与生效区域。",
        "排查当前线上店铺主题、自研应用或 ERP 接口是否依赖涉及的 API / 结账流程。",
        "在测试环境完成回归验证，并记录变更结果以防线上订单或收款异常。",
    ]
    if item.platform == "WooCommerce":
        steps[1] = "检查 WordPress 后台 WooCommerce 核心及第三方扩展插件版本号并评估升级。"
    elif item.platform == "Stripe":
        steps[1] = "登录 Stripe Dashboard 开发者日志，检查 API 版本与 Webhook 回调配置。"

    return RuleImpactCard(
        severity=severity,
        title_zh=title_zh,
        affected_roles=roles[:4],
        deadline=deadline,
        impact_summary_zh=impact_summary_zh,
        verification_steps_zh=steps,
        tags=tags,
    )


def analyze_with_gemini(item: RawFeedItem, api_key: str, model: str | None = None) -> RuleImpactCard:
    """Call Gemini Interactions API with Pydantic JSON Schema structured output and model fallback."""
    from google import genai

    primary = (model or os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL)).strip() or DEFAULT_GEMINI_MODEL
    extra_raw = os.getenv("GEMINI_FALLBACK_MODELS", "").strip()
    fallbacks = (
        [m.strip() for m in extra_raw.split(",") if m.strip()]
        if extra_raw
        else list(DEFAULT_FALLBACK_MODELS)
    )
    candidates = list(dict.fromkeys([primary, *fallbacks]))

    client = genai.Client(api_key=api_key)
    interactions_api = (
        client.interactions.with_options(max_retries=0)
        if hasattr(client.interactions, "with_options")
        else client.interactions
    )
    prompt = (
        "你是服务海外独立站卖家、Shopify/WooCommerce建站服务商与跨境支付团队的首席合规分析师。\n"
        "请基于以下官方一手英文更新，输出严格符合 JSON Schema 的中文风险评估卡片。\n"
        "要求：\n"
        "1. 严禁编造原文未提及的日期、版本号或费率；若无明确截止日期，deadline 填写 '立即生效 / 持续关注'。\n"
        "2. title_zh 不超过 38 个汉字，直指业务/技术后果。\n"
        "3. verification_steps_zh 给出 2-3 条可直接执行的排查步骤。\n\n"
        f"平台: {item.platform}\n"
        f"发布日期: {item.published_at}\n"
        f"原文标题: {item.title}\n"
        f"原文链接: {item.link}\n"
        f"原文摘要: {item.summary_raw}\n"
    )
    last_exc: Exception | None = None
    for idx, candidate in enumerate(candidates):
        try:
            interaction = interactions_api.create(
                model=candidate,
                input=prompt,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": RuleImpactCard.model_json_schema(),
                },
                store=False,
                timeout=30.0,
            )
            if not interaction.output_text:
                raise ValueError(f"{candidate} returned empty output_text")
            return RuleImpactCard.model_validate_json(interaction.output_text)
        except Exception as exc:
            last_exc = exc
            logger.warning("Model %s failed for %s (%s)", candidate, item.item_id, exc)
            if idx + 1 < len(candidates):
                time.sleep(0.5)
    assert last_exc is not None
    raise last_exc


def analyze_item(
    item: RawFeedItem,
    api_key: str | None = None,
    model: str | None = None,
    require_llm: bool = False,
) -> AnalyzedItem:
    """Analyze a RawFeedItem using Gemini when configured, optionally refusing heuristic fallback."""
    key = (api_key if api_key is not None else os.getenv("GEMINI_API_KEY", "")).strip()
    mode: AnalyzerMode = "heuristic"
    if not key:
        if require_llm:
            raise RuntimeError("GEMINI_API_KEY is required when require_llm=True")
        card = analyze_heuristic(item)
    else:
        try:
            card = analyze_with_gemini(item, api_key=key, model=model)
            mode = "gemini"
        except Exception as exc:
            if require_llm:
                raise
            logger.warning("Gemini analysis failed for %s (%s); falling back to heuristic.", item.item_id, exc)
            card = analyze_heuristic(item)

    return AnalyzedItem(
        **item.model_dump(),
        analysis=card,
        analyzer_mode=mode,
    )
