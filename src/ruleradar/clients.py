"""Multi-tenant paid client subscription registry and Ultra break-even ledger."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
from typing import Literal
import uuid

from pydantic import BaseModel, Field

from ruleradar.models import AnalyzedItem, SeverityLevel

MONTHLY_ULTRA_COST_CNY = 1450.0

PlanType = Literal[
    "family_split",
    "trial_19_9",
    "pro_399",
    "agency_1299",
    "visual_pack",
    "report_199",
    "custom_299",
    "custom_599",
    "custom_gig",
]
ChannelType = Literal["feishu", "wecom", "custom", "none"]

_SEVERITY_RANK: dict[SeverityLevel, int] = {"critical": 0, "warning": 1, "info": 2}


def _today_iso() -> str:
    return datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d")


class ClientSubscription(BaseModel):
    """Represents a paying client subscription or custom gig order."""

    client_id: str
    name: str
    plan: PlanType
    channel: ChannelType = "wecom"
    webhook_url: str = ""
    platforms: list[str] = Field(default_factory=list, description="Empty means all platforms")
    min_severity: SeverityLevel = "warning"
    amount_paid_cny: float = 0.0
    paid_at: str = Field(default_factory=_today_iso, description="Payment date YYYY-MM-DD")
    expires_at: str = Field(description="Expiration date YYYY-MM-DD")
    active: bool = True


def _make_client_id(name: str, plan: str) -> str:
    digest = hashlib.sha256(f"{name}::{plan}".encode("utf-8")).hexdigest()
    return f"cli_{digest[:8]}_{uuid.uuid4().hex[:4]}"


class ClientRegistry:
    """Loads/persists paying clients and tracks Google AI Ultra break-even progress."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> list[ClientSubscription]:
        """Load clients from local JSON file, or fallback to CLIENTS_JSON env var."""
        raw_text = ""
        if self.path.exists():
            raw_text = self.path.read_text(encoding="utf-8").strip()
        elif os.getenv("CLIENTS_JSON", "").strip():
            raw_text = os.getenv("CLIENTS_JSON", "").strip()

        if not raw_text:
            return []
        data = json.loads(raw_text)
        return [ClientSubscription.model_validate(item) for item in data]

    def save(self, clients: list[ClientSubscription]) -> None:
        """Persist client registry to local JSON file."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = [c.model_dump(mode="json") for c in clients]
        self.path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def add_client(
        self,
        *,
        name: str,
        plan: PlanType,
        amount_paid_cny: float,
        days: int = 30,
        channel: ChannelType = "wecom",
        webhook_url: str = "",
        platforms: list[str] | None = None,
        min_severity: SeverityLevel = "warning",
        today_iso: str | None = None,
        client_id: str | None = None,
    ) -> ClientSubscription:
        """Register a paying order (or update if explicit client_id given) and save."""
        base_date = date.fromisoformat(today_iso or _today_iso())
        expires_at = (base_date + timedelta(days=days)).isoformat()
        resolved_id = client_id or _make_client_id(name, plan)

        record = ClientSubscription(
            client_id=resolved_id,
            name=name,
            plan=plan,
            channel=channel,
            webhook_url=webhook_url.strip(),
            platforms=[p.strip() for p in (platforms or []) if p.strip()],
            min_severity=min_severity,
            amount_paid_cny=float(amount_paid_cny),
            paid_at=base_date.isoformat(),
            expires_at=expires_at,
            active=True,
        )

        existing = self.load()
        updated = [c for c in existing if c.client_id != resolved_id]
        updated.append(record)
        self.save(updated)
        return record

    def active_webhook_clients(self, today_iso: str | None = None) -> list[ClientSubscription]:
        """Return active, non-expired clients with configured webhook URLs."""
        today = today_iso or _today_iso()
        return [
            c
            for c in self.load()
            if c.active and c.channel != "none" and bool(c.webhook_url.strip()) and c.expires_at >= today
        ]

    @staticmethod
    def filter_items_for_client(
        items: list[AnalyzedItem], client: ClientSubscription
    ) -> list[AnalyzedItem]:
        """Filter compliance items matching a client's subscribed platforms and min severity."""
        max_rank = _SEVERITY_RANK.get(client.min_severity, 2)
        allowed_platforms = {p.lower() for p in client.platforms}
        filtered: list[AnalyzedItem] = []
        for item in items:
            if allowed_platforms and item.platform.lower() not in allowed_platforms:
                continue
            item_rank = _SEVERITY_RANK.get(item.analysis.severity, 2)
            if item_rank <= max_rank:
                filtered.append(item)
        return filtered

    def revenue_summary(self, today_iso: str | None = None) -> dict:
        """Compute current billing-month Ultra ¥1,450 break-even progress and renewal alerts."""
        today_str = today_iso or _today_iso()
        today_dt = date.fromisoformat(today_str)
        soon_dt = (today_dt + timedelta(days=3)).isoformat()
        month_prefix = today_str[:7]

        clients = self.load()
        month_clients = [c for c in clients if (c.paid_at or "").startswith(month_prefix)]
        total_paid = round(sum(c.amount_paid_cny for c in month_clients), 2)
        lifetime_paid = round(sum(c.amount_paid_cny for c in clients), 2)
        remaining = round(max(0.0, MONTHLY_ULTRA_COST_CNY - total_paid), 2)
        recovery_pct = round((total_paid / MONTHLY_ULTRA_COST_CNY) * 100, 1)
        active_clients = [c for c in clients if c.active and c.expires_at >= today_str]
        expiring_soon = [
            c.name
            for c in active_clients
            if today_str <= c.expires_at <= soon_dt
        ]
        return {
            "billing_month": month_prefix,
            "monthly_cost_cny": MONTHLY_ULTRA_COST_CNY,
            "total_paid_cny": total_paid,
            "remaining_to_break_even_cny": remaining,
            "recovery_pct": recovery_pct,
            "total_orders": len(month_clients),
            "lifetime_paid_cny": lifetime_paid,
            "lifetime_orders": len(clients),
            "active_count": len(active_clients),
            "expiring_within_3d": expiring_soon,
        }
