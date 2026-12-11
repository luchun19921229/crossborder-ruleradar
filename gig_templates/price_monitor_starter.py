"""Reusable 10-minute fulfillment starter for ¥299 webpage/price monitoring gigs."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import time

import httpx


def fetch_snapshot(url: str, pattern: str | None = None, timeout: float = 12.0) -> dict:
    """Fetch a webpage and extract matched price/text snippets or a content digest."""
    headers = {"User-Agent": "Mozilla/5.0 (compatible; MonitorBot/1.0)"}
    with httpx.Client(follow_redirects=True, timeout=timeout, headers=headers) as client:
        resp = client.get(url)
        resp.raise_for_status()
        text = resp.text

    clean = re.sub(r"<[^>]+>", " ", text)
    clean = re.sub(r"\s+", " ", clean).strip()
    matches = re.findall(pattern, clean) if pattern else []
    digest = hashlib.sha256(( "|".join(matches) if matches else clean[:4000]).encode("utf-8")).hexdigest()[:16]
    return {
        "url": url,
        "matches": matches[:10],
        "preview": clean[:240],
        "digest": digest,
        "checked_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }


def notify_webhook(webhook_url: str, title: str, message: str) -> bool:
    """Send alert to Feishu or WeCom group bot (auto-detected by URL)."""
    if not webhook_url:
        return False
    if "feishu.cn" in webhook_url or "larksuite.com" in webhook_url:
        payload = {"msg_type": "text", "content": {"text": f"{title}\n{message}"}}
    else:
        payload = {"msgtype": "markdown", "markdown": {"content": f"### {title}\n{message}"}}

    with httpx.Client(timeout=10.0) as client:
        resp = client.post(webhook_url, json=payload)
        resp.raise_for_status()
    return True


def run_once(url: str, state_file: Path, pattern: str | None = None, webhook_url: str = "") -> bool:
    """Compare current snapshot against saved state; notify if changed. Returns True if changed."""
    current = fetch_snapshot(url, pattern=pattern)
    previous = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else None
    state_file.parent.mkdir(parents=True, exist_ok=True)
    state_file.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8")

    if previous is None or previous.get("digest") != current["digest"]:
        msg = (
            f"- 监控网址: {url}\n"
            f"- 变化时间: {current['checked_at']}\n"
            f"- 关键提取: {current['matches'] or current['preview'][:120]}"
        )
        if webhook_url:
            notify_webhook(webhook_url, "🔔 网页/价格监控变动提醒", msg)
        print(msg)
        return True
    print(f"No change detected for {url} at {current['checked_at']}")
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="10-Minute Price/Webpage Monitor Starter")
    parser.add_argument("--url", required=True, help="Target product or announcement URL")
    parser.add_argument("--regex", default=None, help="Optional regex, e.g. '\\$[0-9]+\\.[0-9]{2}'")
    parser.add_argument("--state", type=Path, default=Path("monitor_state.json"))
    parser.add_argument("--webhook", default="", help="Optional Feishu or WeCom webhook URL")
    args = parser.parse_args()
    run_once(args.url, args.state, pattern=args.regex, webhook_url=args.webhook)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
