"""Reusable 10-minute fulfillment starter for ¥299 webpage/price monitoring gigs."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import time

import httpx


_NOISE_BLOCKS_RE = re.compile(
    r"<(script|style|noscript)\b[^>]*>.*?</\1>|<!--.*?-->",
    re.IGNORECASE | re.DOTALL,
)
_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")


def extract_clean_text(html_text: str) -> str:
    """Strip scripts, styles, comments, HTML tags, and collapse whitespace."""
    without_noise = _NOISE_BLOCKS_RE.sub(" ", html_text)
    stripped = _TAG_RE.sub(" ", without_noise)
    return _WS_RE.sub(" ", stripped).strip()


def fetch_snapshot(url: str, pattern: str | None = None, timeout: float = 12.0) -> dict:
    """Fetch a webpage and extract matched price/text snippets or a content digest."""
    headers = {"User-Agent": "Mozilla/5.0 (compatible; MonitorBot/1.0)"}
    with httpx.Client(follow_redirects=True, timeout=timeout, headers=headers) as client:
        resp = client.get(url)
        resp.raise_for_status()
        text = resp.text

    clean = extract_clean_text(text)
    matches = re.findall(pattern, clean) if pattern else []
    digest_source = "|".join(matches) if matches else clean[:4000]
    digest = hashlib.sha256(digest_source.encode("utf-8")).hexdigest()[:16]
    return {
        "url": url,
        "matches": matches[:10],
        "preview": clean[:240],
        "digest": digest,
        "checked_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }


def _validate_api_response(is_feishu: bool, resp: httpx.Response) -> None:
    resp.raise_for_status()
    try:
        data = resp.json()
    except ValueError:
        return
    if not isinstance(data, dict):
        return
    if is_feishu:
        code = data.get("code", data.get("StatusCode", 0))
        if code not in (0, None):
            raise RuntimeError(f"Feishu webhook error {code}: {data}")
    else:
        errcode = data.get("errcode", 0)
        if errcode not in (0, None):
            raise RuntimeError(f"WeCom webhook error {errcode}: {data}")


def notify_webhook(webhook_url: str, title: str, message: str) -> bool:
    """Send alert to Feishu or WeCom group bot and verify JSON API response."""
    if not webhook_url:
        return False
    is_feishu = "feishu.cn" in webhook_url or "larksuite.com" in webhook_url
    if is_feishu:
        payload = {"msg_type": "text", "content": {"text": f"{title}\n{message}"}}
    else:
        payload = {"msgtype": "markdown", "markdown": {"content": f"### {title}\n{message}"}}

    with httpx.Client(timeout=10.0) as client:
        resp = client.post(webhook_url, json=payload)
        _validate_api_response(is_feishu, resp)
    return True


def run_once(
    url: str,
    state_file: Path,
    pattern: str | None = None,
    webhook_url: str = "",
    alert_on_init: bool = False,
) -> bool:
    """Compare snapshot against saved state; persist new state ONLY after alert delivery succeeds."""
    current = fetch_snapshot(url, pattern=pattern)
    previous = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else None
    state_file.parent.mkdir(parents=True, exist_ok=True)

    if previous is None:
        if alert_on_init and webhook_url:
            msg = (
                f"- 监控网址: {url}\n"
                f"- 基线时间: {current['checked_at']}\n"
                f"- 关键提取: {current['matches'] or current['preview'][:120]}"
            )
            notify_webhook(webhook_url, "🔔 网页/价格监控已建基线", msg)
        state_file.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Baseline captured for {url} at {current['checked_at']}")
        return alert_on_init

    if previous.get("digest") != current["digest"]:
        msg = (
            f"- 监控网址: {url}\n"
            f"- 变化时间: {current['checked_at']}\n"
            f"- 关键提取: {current['matches'] or current['preview'][:120]}"
        )
        if webhook_url:
            notify_webhook(webhook_url, "🔔 网页/价格监控变动提醒", msg)
        state_file.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8")
        print(msg)
        return True

    state_file.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"No change detected for {url} at {current['checked_at']}")
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="10-Minute Price/Webpage Monitor Starter")
    parser.add_argument("--url", required=True, help="Target product or announcement URL")
    parser.add_argument("--regex", default=None, help="Optional regex, e.g. '\\$[0-9]+\\.[0-9]{2}'")
    parser.add_argument("--state", type=Path, default=Path("monitor_state.json"))
    parser.add_argument("--webhook", default="", help="Optional Feishu or WeCom webhook URL")
    parser.add_argument("--alert-on-init", action="store_true", help="Send notification on first baseline snapshot")
    args = parser.parse_args()
    run_once(
        args.url,
        args.state,
        pattern=args.regex,
        webhook_url=args.webhook,
        alert_on_init=args.alert_on_init,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
