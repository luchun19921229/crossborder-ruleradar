"""Single serialized autopilot heartbeat, telemetry, and deduplicated memory engine."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

import httpx

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ruleradar.clients import ClientRegistry  # noqa: E402
from ruleradar.env_utils import load_dotenv  # noqa: E402
from ruleradar.fetcher import parse_feed_xml  # noqa: E402
from ruleradar.site_builder import build_static_site  # noqa: E402
from ruleradar.sources import DEFAULT_SOURCES  # noqa: E402
from ruleradar.storage import RadarStorage  # noqa: E402

TRIAL_DIR = ROOT / "trial_run_24h"
LOG_MD = TRIAL_DIR / "STABILITY_LOG.md"
METRICS_JSON = TRIAL_DIR / "heartbeat_metrics.json"
NEW_ALERTS_JSON = TRIAL_DIR / "new_alerts_detected.json"
TELEMETRY_JSON = ROOT / "reflections" / "latest_telemetry.json"
LOCK_FILE = Path("/tmp/ruleradar_autopilot.lock")


def _normalize_text(text: str) -> str:
    return re.sub(r"[\W_]+", "", text.lower(), flags=re.UNICODE)


def append_unique_lessons(memory_file: Path, new_lessons: list[str], date_str: str) -> int:
    """Append punctuation-normalized, deduplicated lessons to MEMORY_LESSONS.md."""
    memory_file.parent.mkdir(parents=True, exist_ok=True)
    existing = memory_file.read_text(encoding="utf-8") if memory_file.exists() else "# 长期经验库\n"
    existing_norm = _normalize_text(existing)

    to_add: list[str] = []
    for raw in new_lessons:
        cleaned = raw.strip().lstrip("- ").strip()
        norm = _normalize_text(cleaned)
        if len(norm) < 6 or norm in existing_norm:
            continue
        to_add.append(cleaned)
        existing_norm += norm

    if not to_add:
        return 0

    block = f"\n## {date_str}（自动反思沉淀）\n" + "".join(f"- {item}\n" for item in to_add)
    memory_file.write_text(existing.rstrip() + "\n" + block, encoding="utf-8")
    return len(to_add)


def merge_backlog(backlog_file: Path, new_items: list[dict], date_str: str) -> int:
    """Merge structured backlog items deduplicating by both id and normalized title."""
    backlog_file.parent.mkdir(parents=True, exist_ok=True)
    existing: list[dict] = (
        json.loads(backlog_file.read_text(encoding="utf-8")) if backlog_file.exists() else []
    )
    by_id = {str(item.get("id", "")): item for item in existing if item.get("id")}
    seen_titles = {_normalize_text(str(item.get("title", ""))) for item in existing}

    added = 0
    for item in new_items:
        iid = str(item.get("id", "")).strip()
        title = str(item.get("title", "")).strip()
        title_norm = _normalize_text(title)
        if not iid or not title or iid in by_id or title_norm in seen_titles:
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
        seen_titles.add(title_norm)
        added += 1

    backlog_file.write_text(json.dumps(existing, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return added


def _check_feeds_single_pass(root: Path) -> tuple[int, int, int, list[dict]]:
    snapshot_path = root / "data" / "latest_items.json"
    known_ids: set[str] = set()
    if snapshot_path.exists():
        known_ids = {item["item_id"] for item in json.loads(snapshot_path.read_text(encoding="utf-8"))}

    ok_count = 0
    latencies_ms: list[float] = []
    new_raw_items: list[dict] = []
    headers = {"User-Agent": "RuleRadar-Autopilot/2.0"}

    with httpx.Client(follow_redirects=True, timeout=12.0, headers=headers) as client:
        for src in DEFAULT_SOURCES:
            t0 = time.perf_counter()
            try:
                resp = client.get(src.url)
                resp.raise_for_status()
                latencies_ms.append((time.perf_counter() - t0) * 1000.0)
                parsed = parse_feed_xml(resp.text, src, limit=4)
                if parsed:
                    ok_count += 1
                for item in parsed:
                    if item.item_id not in known_ids:
                        new_raw_items.append(item.model_dump(mode="json"))
            except Exception:
                continue

    avg_ms = int(round(sum(latencies_ms) / len(latencies_ms))) if latencies_ms else 0
    return ok_count, len(DEFAULT_SOURCES), avg_ms, new_raw_items


def _maybe_sync_with_gemini(root: Path, new_alerts_count: int) -> bool:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or new_alerts_count == 0:
        return False
    cmd = [sys.executable, "-m", "ruleradar.cli", "--root", str(root), "sync", "--limit-per-source", "4", "--require-llm"]
    if os.getenv("ENABLE_AUTO_NOTIFY", "").strip() == "1":
        cmd.append("--notify")
    proc = subprocess.run(cmd, cwd=str(root), capture_output=True, text=True)
    return proc.returncode == 0


def _run_gig_scout() -> tuple[list[dict], bool]:
    spec = importlib.util.spec_from_file_location("scout_live_gigs", ROOT / "scripts" / "scout_live_gigs.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["scout_live_gigs"] = mod
    spec.loader.exec_module(mod)
    leads, fetch_ok = mod.scout_v2ex()
    mod.write_leads_artifacts(leads, fetch_ok=fetch_ok)
    return leads, fetch_ok


def _check_commercial_readiness(root: Path) -> tuple[bool, list[str]]:
    missing: list[str] = []
    config_path = root / "config.json"
    config_data = json.loads(config_path.read_text(encoding="utf-8")) if config_path.exists() else {}
    contact_wx = str(config_data.get("contact_wechat", "")).strip()
    if not contact_wx or "请替换" in contact_wx:
        missing.append("真实微信号")
    if not (root / "dist" / "qr-pay.png").exists():
        missing.append("dist/qr-pay.png")
    if not os.getenv("GEMINI_API_KEY", "").strip():
        missing.append("GEMINI_API_KEY")
    return len(missing) == 0, missing


def _check_assets(root: Path) -> tuple[bool, list[str]]:
    required = [
        root / "dist" / "index.html",
        root / "dist" / "calculator.html",
        root / "dist" / "portfolio.html",
        root / "owner" / "gig-factory-kit.html",
        root / "owner" / "promo-cards.html",
    ]
    missing = [str(p.relative_to(root)) for p in required if not p.exists() or p.stat().st_size == 0]
    return len(missing) == 0, missing


def run_tick(label: str = "Autopilot-Tick") -> dict:
    load_dotenv(ROOT / ".env")
    TRIAL_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")

    feeds_ok, feeds_total, avg_ms, new_alerts = _check_feeds_single_pass(ROOT)
    auto_synced = _maybe_sync_with_gemini(ROOT, len(new_alerts))
    if auto_synced:
        pending_alerts: list[dict] = []
    else:
        pending_alerts = new_alerts

    # Always overwrite so resolved alerts don't leave stale counts behind.
    NEW_ALERTS_JSON.write_text(json.dumps(pending_alerts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    leads, v2ex_ok = _run_gig_scout()

    # Always keep dist/ and owner/ synced with live clients.json and config.json.
    storage = RadarStorage(ROOT / "data" / "ruleradar.db", ROOT / "data" / "latest_items.json")
    storage.seed_from_snapshot()
    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8")) if (ROOT / "config.json").exists() else {}
    registry = ClientRegistry(ROOT / "data" / "clients.json")
    rev = registry.revenue_summary()
    build_static_site(storage.load_snapshot(), config=config, dist_dir=ROOT / "dist", revenue_summary=rev)

    assets_ok, missing_assets = _check_assets(ROOT)
    commercial_ready, commercial_missing = _check_commercial_readiness(ROOT)

    readiness = {
        "has_gemini_key": bool(os.getenv("GEMINI_API_KEY", "").strip()),
        "has_auto_notify_enabled": os.getenv("ENABLE_AUTO_NOTIFY", "").strip() == "1",
        "has_real_wechat": "真实微信号" not in commercial_missing,
        "has_qr_png": "dist/qr-pay.png" not in commercial_missing,
    }

    fp_payload = {
        "new_alert_ids": sorted(a["item_id"] for a in pending_alerts),
        "qualified_gig_ids": sorted(g["id"] for g in leads),
        "monthly_paid_cny": rev["total_paid_cny"],
        "readiness": readiness,
    }
    state_fingerprint = hashlib.sha256(
        json.dumps(fp_payload, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]

    record = {
        "timestamp": ts,
        "label": label,
        "feeds_ok": feeds_ok,
        "feeds_total": feeds_total,
        "avg_latency_ms": avg_ms,
        "new_alerts_pending": len(pending_alerts),
        "auto_synced": auto_synced,
        "v2ex_ok": v2ex_ok,
        "qualified_gigs_count": len(leads),
        "assets_ok": assets_ok,
        "missing_assets": missing_assets,
        "commercial_ready": commercial_ready,
        "commercial_missing": commercial_missing,
    }

    history: list[dict] = json.loads(METRICS_JSON.read_text(encoding="utf-8")) if METRICS_JSON.exists() else []
    history.append(record)
    METRICS_JSON.write_text(json.dumps(history[-100:], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if not LOG_MD.exists():
        LOG_MD.write_text(
            "# RuleRadar 巡检稳定性日志\n\n"
            "| 时间 | 标签 | 官方源 | 延迟 | 待同步新告警 | V2EX合格单 | 资产与收款就绪度 |\n"
            "| :--- | :--- | :---: | :---: | :---: | :---: | :--- |\n",
            encoding="utf-8",
        )
    v2ex_str = f"{len(leads)} 条" if v2ex_ok else "连接失败"
    ready_str = "✅ 就绪" if (assets_ok and commercial_ready) else "⚠️ 缺 " + ",".join(missing_assets + commercial_missing)
    with LOG_MD.open("a", encoding="utf-8") as f:
        f.write(
            f"| {ts} | {label} | {feeds_ok}/{feeds_total} | {avg_ms} ms | {len(pending_alerts)} 条 | {v2ex_str} | {ready_str} |\n"
        )

    telemetry = {
        "generated_at": ts,
        "state_fingerprint": state_fingerprint,
        "latest_tick": record,
        "revenue": rev,
        "qualified_gigs_top5": [
            {"id": g["id"], "title": g["title"], "score": g["score"], "fit_label": g["fit_label"]}
            for g in leads[:5]
        ],
        "new_alerts_pending_count": len(pending_alerts),
        "readiness": readiness,
    }
    TELEMETRY_JSON.parent.mkdir(parents=True, exist_ok=True)
    TELEMETRY_JSON.write_text(json.dumps(telemetry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"[{label}] fp={state_fingerprint} | feeds={feeds_ok}/{feeds_total} ({avg_ms}ms) | "
        f"pending_alerts={len(pending_alerts)} | v2ex_ok={v2ex_ok} gigs={len(leads)} | "
        f"missing={','.join(commercial_missing) or 'none'}"
    )
    return telemetry


def main() -> int:
    parser = argparse.ArgumentParser(description="Run one locked RuleRadar autopilot tick")
    parser.add_argument("--label", default="Autopilot-Tick")
    args = parser.parse_args()

    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOCK_FILE.open("w", encoding="utf-8") as lock_fp:
        try:
            fcntl.flock(lock_fp.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("Another autopilot_tick instance is already running; skipping cleanly.")
            return 0
        rec = run_tick(label=args.label)
        latest = rec["latest_tick"]
        return 0 if latest["assets_ok"] and latest["feeds_ok"] >= 7 else 1


if __name__ == "__main__":
    raise SystemExit(main())
