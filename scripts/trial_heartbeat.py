"""24-hour autonomous trial heartbeat: verifies 9 feeds, live gig leads, pytest, and assets."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import httpx

from ruleradar.fetcher import parse_feed_xml
from ruleradar.sources import DEFAULT_SOURCES


ROOT = Path(__file__).resolve().parent.parent
TRIAL_DIR = ROOT / "trial_run_24h"
LOG_MD = TRIAL_DIR / "STABILITY_LOG.md"
METRICS_JSON = TRIAL_DIR / "heartbeat_metrics.json"
NEW_ALERTS_JSON = TRIAL_DIR / "new_alerts_detected.json"


def _check_feeds() -> tuple[int, int, int, list[dict]]:
    """Fetch all 9 feeds safely without mutating data/latest_items.json."""
    snapshot_path = ROOT / "data" / "latest_items.json"
    known_ids: set[str] = set()
    if snapshot_path.exists():
        known_ids = {item["item_id"] for item in json.loads(snapshot_path.read_text(encoding="utf-8"))}

    ok_count = 0
    latencies_ms: list[float] = []
    new_raw_items: list[dict] = []
    headers = {"User-Agent": "RuleRadar-Heartbeat/1.0"}

    with httpx.Client(follow_redirects=True, timeout=12.0, headers=headers) as client:
        for src in DEFAULT_SOURCES:
            t0 = time.perf_counter()
            try:
                resp = client.get(src.url)
                resp.raise_for_status()
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                latencies_ms.append(elapsed_ms)
                parsed = parse_feed_xml(resp.text, src, limit=3)
                if parsed:
                    ok_count += 1
                for item in parsed:
                    if item.item_id not in known_ids:
                        new_raw_items.append(item.model_dump(mode="json"))
            except Exception:
                continue

    avg_ms = int(round(sum(latencies_ms) / len(latencies_ms))) if latencies_ms else 0
    return ok_count, len(DEFAULT_SOURCES), avg_ms, new_raw_items


def _check_commercial_readiness() -> tuple[bool, list[str]]:
    missing: list[str] = []
    config_path = ROOT / "config.json"
    config_data = json.loads(config_path.read_text(encoding="utf-8")) if config_path.exists() else {}
    contact_wx = str(config_data.get("contact_wechat", "")).strip()
    if not contact_wx or "请替换" in contact_wx:
        missing.append("真实微信号")
    if not (ROOT / "dist" / "qr-pay.png").exists():
        missing.append("dist/qr-pay.png")
    return len(missing) == 0, missing


def _run_gig_scout() -> tuple[int, int]:
    spec = importlib.util.spec_from_file_location(
        "scout_live_gigs", ROOT / "scripts" / "scout_live_gigs.py"
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["scout_live_gigs"] = mod
    spec.loader.exec_module(mod)
    leads = mod.scout_v2ex()
    mod.write_leads_artifacts(leads)
    positive = sum(1 for item in leads if item["score"] > 0)
    return len(leads), positive


def _run_pytest() -> tuple[bool, str]:
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    last_line = (proc.stdout or proc.stderr or "").strip().splitlines()[-1] if (proc.stdout or proc.stderr) else ""
    return proc.returncode == 0, last_line


def _check_assets() -> tuple[bool, list[str]]:
    required = [
        ROOT / "dist" / "index.html",
        ROOT / "dist" / "calculator.html",
        ROOT / "dist" / "portfolio.html",
        ROOT / "owner" / "gig-factory-kit.html",
        ROOT / "owner" / "promo-cards.html",
        TRIAL_DIR / "assets" / "ruleradar_demo_showcase.mp4",
    ]
    missing = [str(p.relative_to(ROOT)) for p in required if not p.exists() or p.stat().st_size == 0]
    return len(missing) == 0, missing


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


def _maybe_auto_sync(new_alerts_count: int) -> bool:
    """When GEMINI_API_KEY is set and new official changes appear, sync & rebuild dist/."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or new_alerts_count == 0:
        return False
    cmd = [sys.executable, "-m", "ruleradar.cli", "sync", "--limit-per-source", "4"]
    if os.getenv("ENABLE_AUTO_NOTIFY", "").strip() == "1":
        cmd.append("--notify")
    proc = subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True)
    return proc.returncode == 0


def _refresh_telemetry() -> None:
    spec = importlib.util.spec_from_file_location(
        "evolution_engine", ROOT / "scripts" / "evolution_engine.py"
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["evolution_engine"] = mod
    spec.loader.exec_module(mod)
    mod.build_daily_telemetry(ROOT)


def run_heartbeat(label: str = "Scheduled-Heartbeat") -> dict:
    _load_dotenv_safe(ROOT / ".env")
    TRIAL_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")

    feeds_ok, feeds_total, avg_ms, new_alerts = _check_feeds()
    if new_alerts:
        NEW_ALERTS_JSON.write_text(
            json.dumps(new_alerts, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    auto_synced = _maybe_auto_sync(len(new_alerts))

    gigs_total, gigs_matched = _run_gig_scout()
    tests_ok, test_summary = _run_pytest()
    assets_ok, missing_assets = _check_assets()
    commercial_ready, commercial_missing = _check_commercial_readiness()

    record = {
        "timestamp": ts,
        "label": label,
        "feeds_ok": feeds_ok,
        "feeds_total": feeds_total,
        "avg_latency_ms": avg_ms,
        "new_alerts_count": len(new_alerts),
        "gigs_total": gigs_total,
        "gigs_matched": gigs_matched,
        "tests_ok": tests_ok,
        "test_summary": test_summary,
        "assets_ok": assets_ok,
        "missing_assets": missing_assets,
        "commercial_ready": commercial_ready,
        "commercial_missing": commercial_missing,
    }

    history: list[dict] = []
    if METRICS_JSON.exists():
        history = json.loads(METRICS_JSON.read_text(encoding="utf-8"))
    history.append(record)
    METRICS_JSON.write_text(json.dumps(history, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if not LOG_MD.exists():
        LOG_MD.write_text(
            "# RuleRadar 24 小时试运行稳定性巡检日志\n\n"
            "| 时间 | 周期标签 | 官方源连通 | 平均延迟 | 新捕获更新 | 公开外包线索(命中/总) | Pytest | 媒体与网页资产 |\n"
            "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |\n",
            encoding="utf-8",
        )

    tech_str = "✅ 技术完整" if assets_ok else "❌ 缺 " + ",".join(missing_assets)
    biz_str = "✅ 可收款" if commercial_ready else "⚠️ 商业缺 " + ",".join(commercial_missing)
    row = (
        f"| {ts} | {label} | {feeds_ok}/{feeds_total} | {avg_ms} ms | {len(new_alerts)} 条{'(已自动同步)' if auto_synced else ''} | "
        f"{gigs_matched}/{gigs_total} | {'✅ PASS' if tests_ok else '❌ FAIL'} ({test_summary}) | "
        f"{tech_str} / {biz_str} |\n"
    )
    with LOG_MD.open("a", encoding="utf-8") as f:
        f.write(row)

    _refresh_telemetry()

    print(
        f"[{label}] feeds={feeds_ok}/{feeds_total} ({avg_ms}ms) | new_alerts={len(new_alerts)} | "
        f"auto_synced={auto_synced} | gigs={gigs_matched}/{gigs_total} | pytest={'PASS' if tests_ok else 'FAIL'} | "
        f"tech={'OK' if assets_ok else 'MISSING'} | commercial={'READY' if commercial_ready else 'MISSING:' + ','.join(commercial_missing)}"
    )
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description="Run one 24h trial stability heartbeat")
    parser.add_argument("--label", default="Scheduled-Heartbeat")
    args = parser.parse_args()
    rec = run_heartbeat(label=args.label)
    return 0 if rec["tests_ok"] and rec["assets_ok"] and rec["feeds_ok"] >= 7 else 1


if __name__ == "__main__":
    raise SystemExit(main())
