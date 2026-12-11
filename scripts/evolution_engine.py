"""Telemetry aggregator, deduplicated reflection memory, and safe backlog evolution engine."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path

def _load_dotenv_safe(env_path: Path) -> None:
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ and val:
            os.environ[key] = val


def build_daily_telemetry(root: Path) -> dict:
    """Aggregate runtime health, revenue ledger, live gigs, and readiness booleans (no secrets)."""
    import sys

    src_dir = str(root / "src")
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)
    from ruleradar.clients import ClientRegistry

    _load_dotenv_safe(root / ".env")

    metrics_path = root / "trial_run_24h" / "heartbeat_metrics.json"
    metrics: list[dict] = (
        json.loads(metrics_path.read_text(encoding="utf-8"))
        if metrics_path.exists()
        else []
    )
    latest_hb = metrics[-1] if metrics else {}
    total_runs = len(metrics)
    healthy_runs = sum(
        1 for m in metrics if m.get("tests_ok") and m.get("assets_ok") and m.get("feeds_ok", 0) >= 7
    )
    uptime_pct = round((healthy_runs / total_runs) * 100, 1) if total_runs else 0.0

    gigs_path = root / "trial_run_24h" / "live_gigs.json"
    gigs: list[dict] = (
        json.loads(gigs_path.read_text(encoding="utf-8")) if gigs_path.exists() else []
    )

    alerts_path = root / "trial_run_24h" / "new_alerts_detected.json"
    new_alerts: list[dict] = (
        json.loads(alerts_path.read_text(encoding="utf-8")) if alerts_path.exists() else []
    )

    registry = ClientRegistry(root / "data" / "clients.json")
    rev = registry.revenue_summary()

    config_path = root / "config.json"
    config_data = json.loads(config_path.read_text(encoding="utf-8")) if config_path.exists() else {}
    contact_wx = str(config_data.get("contact_wechat", ""))
    has_real_wechat = bool(contact_wx.strip()) and "请替换" not in contact_wx

    git_config = root / ".git" / "config"
    has_git_remote = git_config.exists() and '[remote "' in git_config.read_text(encoding="utf-8")

    telemetry = {
        "generated_at": datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S %Z"),
        "heartbeat_runs": total_runs,
        "uptime_pct": uptime_pct,
        "latest_heartbeat": latest_hb,
        "revenue": rev,
        "live_gigs_count": len(gigs),
        "live_gigs_top5": [
            {"id": g.get("id"), "title": g.get("title"), "score": g.get("score"), "quote": g.get("suggested_quote")}
            for g in gigs[:5]
        ],
        "new_alerts_pending_count": len(new_alerts),
        "readiness": {
            "has_gemini_key": bool(os.getenv("GEMINI_API_KEY", "").strip()),
            "has_auto_notify_enabled": os.getenv("ENABLE_AUTO_NOTIFY", "").strip() == "1",
            "has_real_wechat": has_real_wechat,
            "has_qr_png": (root / "dist" / "qr-pay.png").exists(),
            "has_git_remote": has_git_remote,
        },
    }

    out_path = root / "reflections" / "latest_telemetry.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(telemetry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return telemetry


def append_unique_lessons(memory_file: Path, new_lessons: list[str], date_str: str) -> int:
    """Append deduplicated durable lessons to MEMORY_LESSONS.md."""
    memory_file.parent.mkdir(parents=True, exist_ok=True)
    existing = memory_file.read_text(encoding="utf-8") if memory_file.exists() else "# 长期经验库\n"
    existing_lower = existing.lower()

    to_add: list[str] = []
    for raw in new_lessons:
        cleaned = raw.strip().lstrip("- ").strip()
        if not cleaned or len(cleaned) < 6:
            continue
        if cleaned.lower() in existing_lower:
            continue
        to_add.append(cleaned)
        existing_lower += "\n" + cleaned.lower()

    if not to_add:
        return 0

    block = f"\n## {date_str}（自动反思沉淀）\n" + "".join(f"- {item}\n" for item in to_add)
    memory_file.write_text(existing.rstrip() + "\n" + block, encoding="utf-8")
    return len(to_add)


def merge_backlog(backlog_file: Path, new_items: list[dict], date_str: str) -> int:
    """Merge structured backlog items by id without overwriting completed items."""
    backlog_file.parent.mkdir(parents=True, exist_ok=True)
    existing: list[dict] = (
        json.loads(backlog_file.read_text(encoding="utf-8")) if backlog_file.exists() else []
    )
    by_id = {str(item.get("id", "")): item for item in existing if item.get("id")}

    added = 0
    for item in new_items:
        iid = str(item.get("id", "")).strip()
        title = str(item.get("title", "")).strip()
        if not iid or not title:
            continue
        if iid in by_id:
            continue
        risk = item.get("risk_level", "safe_local")
        if risk not in ("safe_local", "needs_human"):
            risk = "safe_local"
        entry = {
            "id": iid,
            "title": title,
            "risk_level": risk,
            "status": "pending",
            "rationale": str(item.get("rationale", "")).strip(),
            "created_at": date_str,
        }
        existing.append(entry)
        by_id[iid] = entry
        added += 1

    backlog_file.write_text(json.dumps(existing, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return added


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parent.parent
    snap = build_daily_telemetry(repo_root)
    print(json.dumps(snap, ensure_ascii=False, indent=2))
