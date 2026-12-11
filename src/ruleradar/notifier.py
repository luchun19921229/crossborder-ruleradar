"""Multi-channel B2B digest renderer and Feishu / WeCom webhook notifier."""

from __future__ import annotations

import logging
import os

from typing import TYPE_CHECKING

import httpx

from ruleradar.models import AnalyzedItem
from ruleradar.sources import DEFAULT_SOURCES

if TYPE_CHECKING:
    from ruleradar.clients import ClientSubscription

logger = logging.getLogger(__name__)


def render_daily_digest_markdown(
    items: list[AnalyzedItem],
    generated_date: str,
    source_count: int | None = None,
) -> str:
    """Render a clean executive Chinese compliance briefing ready for paid B2B clients."""
    critical = [i for i in items if i.analysis.severity == "critical"]
    warning = [i for i in items if i.analysis.severity == "warning"]
    info = [i for i in items if i.analysis.severity == "info"]
    total_sources = source_count if source_count is not None else len(DEFAULT_SOURCES)

    lines: list[str] = [
        f"# RuleRadar 出海合规哨兵 · 每日平台规则变更影响清单 ({generated_date})",
        "",
        f"> 本期共监控 **{total_sources}** 个海外官方一手更新源，收录 **{len(items)}** 条最新变更："
        f"🔴 紧急必改 **{len(critical)}** 条 · 🟡 重点关注 **{len(warning)}** 条 · 🔵 常规动态 **{len(info)}** 条",
        "",
    ]

    sections = [
        ("🔴 紧急必改 (Critical — 涉及废弃/安全/强制迁移)", critical),
        ("🟡 重点关注 (Warning — 涉及结账/API行为变化)", warning),
        ("🔵 常规动态 (Info — 新能力与生态发布)", info),
    ]

    for heading, group in sections:
        if not group:
            continue
        lines.append(f"## {heading}")
        lines.append("")
        for idx, item in enumerate(group, 1):
            a = item.analysis
            roles = " / ".join(a.affected_roles)
            tags = " · ".join(a.tags)
            lines.append(f"### {idx}. [{item.platform}] {a.title_zh}")
            lines.append(f"- **原文标题**：{item.title}（发布日期：{item.published_at}）")
            lines.append(f"- **受影响角色**：{roles}")
            lines.append(f"- **关键时间/截止**：`{a.deadline}` | **标签**：{tags}")
            lines.append(f"- **影响研判**：{a.impact_summary_zh}")
            lines.append("- **三步验证清单**：")
            for step_i, step in enumerate(a.verification_steps_zh, 1):
                lines.append(f"  {step_i}. {step}")
            lines.append(f"- **官方出处**：{item.link}")
            lines.append("")

    lines.extend(
        [
            "---",
            "*由 RuleRadar 出海合规哨兵自动巡检生成 · 仅采信官方一手公开更新，不触碰任何私有商户数据。*",
        ]
    )
    return "\n".join(lines).strip() + "\n"


def _truncate_utf8_bytes(text: str, max_bytes: int) -> str:
    """Safely truncate text so its UTF-8 encoding does not exceed max_bytes."""
    raw = text.encode("utf-8")
    if len(raw) <= max_bytes:
        return text
    suffix = "\n...(已截断，请打开完整看板查看)"
    suffix_bytes = suffix.encode("utf-8")
    budget = max(0, max_bytes - len(suffix_bytes))
    sliced = raw[:budget].decode("utf-8", errors="ignore").rstrip()
    return sliced + suffix


def _first_step(item: AnalyzedItem) -> str:
    steps = item.analysis.verification_steps_zh
    return steps[0] if steps else "请对照官方原文链接核对受影响范围与配置。"


def _validate_webhook_response(channel: str, resp: httpx.Response) -> None:
    """Verify HTTP status AND platform JSON error codes (Feishu/WeCom return HTTP 200 on error)."""
    resp.raise_for_status()
    if channel not in ("feishu", "wecom"):
        return
    try:
        data = resp.json()
    except ValueError:
        return
    if not isinstance(data, dict):
        return
    if channel == "feishu":
        code = data.get("code", data.get("StatusCode", 0))
        if code not in (0, None):
            msg = data.get("msg") or data.get("StatusMessage") or str(data)
            raise RuntimeError(f"Feishu API error {code}: {msg}")
    elif channel == "wecom":
        errcode = data.get("errcode", 0)
        if errcode not in (0, None):
            errmsg = data.get("errmsg") or str(data)
            raise RuntimeError(f"WeCom API error {errcode}: {errmsg}")


def build_feishu_payload(items: list[AnalyzedItem], portal_url: str = "") -> dict:
    """Build a Feishu interactive card payload summarizing top alerts."""
    top_items = [i for i in items if i.analysis.severity in ("critical", "warning")][:6] or items[:5]
    critical_cnt = sum(1 for i in items if i.analysis.severity == "critical")
    warning_cnt = sum(1 for i in items if i.analysis.severity == "warning")

    elements: list[dict] = [
        {
            "tag": "markdown",
            "content": (
                f"**今日高优告警**：🔴 紧急 **{critical_cnt}** 条 | 🟡 关注 **{warning_cnt}** 条\n"
                "以下为最需优先排查的海外平台官方规则变动："
            ),
        },
        {"tag": "hr"},
    ]

    for item in top_items:
        badge = {"critical": "🔴", "warning": "🟡", "info": "🔵"}[item.analysis.severity]
        roles = "、".join(item.analysis.affected_roles[:2])
        elements.append(
            {
                "tag": "markdown",
                "content": (
                    f"{badge} **[{item.platform}] {item.analysis.title_zh}**\n"
                    f"受影响：{roles} | 节点：`{item.analysis.deadline}`\n"
                    f"验证：{_first_step(item)}\n"
                    f"[查看官方原文]({item.link})"
                ),
            }
        )

    if portal_url:
        elements.append(
            {
                "tag": "action",
                "actions": [
                    {
                        "tag": "button",
                        "text": {"tag": "plain_text", "content": "打开完整合规看板"},
                        "type": "primary",
                        "url": portal_url,
                    }
                ],
            }
        )

    return {
        "msg_type": "interactive",
        "card": {
            "header": {
                "title": {"tag": "plain_text", "content": "RuleRadar 出海合规哨兵 · 每日预警"},
                "template": "red" if critical_cnt > 0 else "blue",
            },
            "elements": elements,
        },
    }


def build_wecom_payload(items: list[AnalyzedItem]) -> dict:
    """Build a WeCom (企业微信) group bot markdown message payload."""
    top_items = [i for i in items if i.analysis.severity in ("critical", "warning")][:6] or items[:5]
    critical_cnt = sum(1 for i in items if i.analysis.severity == "critical")
    warning_cnt = sum(1 for i in items if i.analysis.severity == "warning")

    lines = [
        "### RuleRadar 出海合规哨兵 · 每日平台变动",
        f"> 🔴 紧急必改 <font color=\"warning\">{critical_cnt}</font> 条 · 🟡 重点关注 {warning_cnt} 条",
        "",
    ]
    for item in top_items:
        badge = {"critical": "🔴", "warning": "🟡", "info": "🔵"}[item.analysis.severity]
        lines.append(f"{badge} **[{item.platform}] {item.analysis.title_zh}**")
        lines.append(f"- 截止：`{item.analysis.deadline}` | [官方链接]({item.link})")
        lines.append(f"- 排查：{_first_step(item)}")
        lines.append("")

    content = _truncate_utf8_bytes("\n".join(lines), 3900)
    return {"msgtype": "markdown", "markdown": {"content": content}}


def _payload_for_channel(
    channel: str, items: list[AnalyzedItem], portal_url: str = ""
) -> dict:
    if channel == "feishu":
        return build_feishu_payload(items, portal_url=portal_url)
    if channel == "wecom":
        return build_wecom_payload(items)
    return {
        "count": len(items),
        "items": [i.model_dump(mode="json") for i in items[:10]],
    }


def dispatch_webhooks(
    items: list[AnalyzedItem],
    portal_url: str = "",
    clients: list[ClientSubscription] | None = None,
    allow_heuristic: bool = False,
) -> dict[str, bool]:
    """Send notifications to global env webhooks and active multi-tenant paid clients."""
    from ruleradar.clients import ClientRegistry

    sendable = (
        list(items)
        if allow_heuristic
        else [i for i in items if i.analyzer_mode != "heuristic"]
    )
    results: dict[str, bool] = {}
    if not sendable:
        return results

    targets: list[tuple[str, str, str, dict]] = []

    feishu_url = os.getenv("FEISHU_WEBHOOK_URL", "").strip()
    if feishu_url:
        targets.append(("feishu", "feishu", feishu_url, build_feishu_payload(sendable, portal_url=portal_url)))

    wecom_url = os.getenv("WECOM_WEBHOOK_URL", "").strip()
    if wecom_url:
        targets.append(("wecom", "wecom", wecom_url, build_wecom_payload(sendable)))

    custom_url = os.getenv("CUSTOM_WEBHOOK_URL", "").strip()
    if custom_url:
        targets.append(("custom", "custom", custom_url, _payload_for_channel("custom", sendable, portal_url)))

    for client in clients or []:
        if not client.active or client.channel == "none" or not client.webhook_url.strip():
            continue
        scoped_items = ClientRegistry.filter_items_for_client(sendable, client)
        if not scoped_items:
            continue
        targets.append(
            (
                f"client:{client.client_id}",
                client.channel,
                client.webhook_url.strip(),
                _payload_for_channel(client.channel, scoped_items, portal_url),
            )
        )

    if not targets:
        return results

    with httpx.Client(timeout=10.0) as client_http:
        for name, channel, url, payload in targets:
            try:
                resp = client_http.post(url, json=payload)
                _validate_webhook_response(channel, resp)
                results[name] = True
            except Exception as exc:
                logger.warning("Webhook %s failed: %s", name, exc)
                results[name] = False
    return results
