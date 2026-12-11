"""Core Pydantic data models for RuleRadar."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field


SeverityLevel = Literal["critical", "warning", "info"]
AnalyzerMode = Literal["gemini", "heuristic", "curated"]


class FeedSource(BaseModel):
    """Definition of an official primary changelog or release feed."""

    id: str
    name: str
    platform: str
    category: str
    url: str


class RawFeedItem(BaseModel):
    """Normalized item extracted from an RSS 2.0 or Atom XML feed."""

    item_id: str
    source_id: str
    platform: str
    title: str
    link: str
    published_at: str = Field(description="ISO date string YYYY-MM-DD")
    summary_raw: str


class RuleImpactCard(BaseModel):
    """Structured Chinese compliance impact card (also used as Gemini JSON Schema)."""

    severity: SeverityLevel = Field(
        description="critical for breaking changes/deprecations/mandatory compliance/security; warning for upcoming API/feature shifts; info for general releases."
    )
    title_zh: str = Field(
        description="Concise, actionable Chinese headline summarizing the change (<= 40 characters)."
    )
    affected_roles: list[str] = Field(
        min_length=1,
        description="List of affected B2B roles in Chinese, e.g. Shopify独立站卖家, 建站/插件服务商, 跨境收单与财务, Amazon工具商.",
    )
    deadline: str = Field(
        description="Explicit cutoff date or rollout window if stated, otherwise '立即生效 / 持续关注'."
    )
    impact_summary_zh: str = Field(
        description="2-3 crisp sentences in plain Chinese explaining business or technical impact."
    )
    verification_steps_zh: list[str] = Field(
        min_length=1,
        description="2-3 concrete, actionable steps to verify or remediate.",
    )
    tags: list[str] = Field(
        description="2-4 short tags in Chinese such as API废弃, 结账与支付, 税务合规, SDK升级, 安全风控."
    )


class AnalyzedItem(RawFeedItem):
    """Persisted and renderable compliance intelligence item."""

    analysis: RuleImpactCard
    analyzer_mode: AnalyzerMode = "heuristic"
