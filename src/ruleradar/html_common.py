"""Shared CSS, navigation, clipboard helpers, and config pricing lookup for HTML builders."""

from __future__ import annotations

import html
import json


COMMON_CSS = """
    :root {
      --bg: #0b1020;
      --surface: #121931;
      --surface-2: #192242;
      --border: #27345e;
      --text: #eef2ff;
      --muted: #98a6cc;
      --primary: #5b8cff;
      --primary-glow: rgba(91, 140, 255, 0.18);
      --critical: #ff5d6c;
      --critical-bg: rgba(255, 93, 108, 0.14);
      --warning: #ffb84d;
      --warning-bg: rgba(255, 184, 77, 0.14);
      --info: #4dd4ac;
      --info-bg: rgba(77, 212, 172, 0.14);
      --radius: 14px;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { max-width: 100%; overflow-x: hidden; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Segoe UI", Roboto, sans-serif;
      background: radial-gradient(circle at top right, #172347 0%, var(--bg) 52%);
      color: var(--text);
      line-height: 1.6;
      min-height: 100vh;
    }
    a { color: #8ab4ff; text-decoration: none; }
    a:hover { text-decoration: underline; }
    .container { max-width: 1180px; margin: 0 auto; padding: 24px 20px 80px; }
    .topbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 20px;
      padding: 12px 18px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 14px;
    }
    .nav-links { display: flex; gap: 10px; flex-wrap: wrap; }
    .nav-link {
      padding: 7px 14px;
      border-radius: 9px;
      font-size: 14px;
      font-weight: 600;
      color: var(--muted);
      border: 1px solid transparent;
    }
    .nav-link.active, .nav-link:hover {
      background: var(--primary-glow);
      color: #fff;
      border-color: rgba(91,140,255,0.4);
      text-decoration: none;
    }
    .btn {
      cursor: pointer;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      padding: 10px 16px;
      border-radius: 10px;
      font-size: 14px;
      font-weight: 600;
      transition: all 0.15s ease;
      text-align: center;
    }
    .btn:hover { border-color: var(--primary); transform: translateY(-1px); }
    .btn-primary {
      background: linear-gradient(135deg, #4b7bec, #3867d6);
      border-color: #5b8cff;
      color: #fff;
    }
    .modal-backdrop {
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(5, 8, 18, 0.78);
      z-index: 100;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }
    .modal-backdrop.open { display: flex; }
    .modal {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 18px;
      max-width: 540px;
      width: 100%;
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .meta-box {
      background: var(--surface-2);
      border-radius: 10px;
      padding: 10px 12px;
      font-size: 13px;
      display: flex;
      flex-direction: column;
      gap: 5px;
    }
"""

CLIPBOARD_JS = """
    function copyTextWithFallback(text, successMsg) {
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(text).then(
          () => alert(successMsg),
          () => fallbackExecCopy(text, successMsg)
        );
      } else {
        fallbackExecCopy(text, successMsg);
      }
    }
    function fallbackExecCopy(text, successMsg) {
      try {
        const ta = document.createElement('textarea');
        ta.value = text;
        ta.style.position = 'fixed';
        ta.style.left = '-9999px';
        document.body.appendChild(ta);
        ta.focus();
        ta.select();
        const ok = document.execCommand('copy');
        document.body.removeChild(ta);
        if (ok) {
          alert(successMsg);
          return;
        }
      } catch (e) {}
      window.prompt('当前环境受限，请全选并复制：', text);
    }
"""


def escape_json_for_script(data: object) -> str:
    """Safely serialize JSON for inline <script> tag embedding."""
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def render_topbar(brand_name: str, active: str) -> str:
    """Render shared public portal navigation bar."""
    links = [
        ("index", "./index.html", "📡 合规预警看板"),
        ("calculator", "./calculator.html", "🧮 独立站毛利&拒付生死线计算器"),
        ("portfolio", "./portfolio.html", "⚡ 24h 极速定制与作品集"),
    ]
    nav_html = "".join(
        f'<a class="nav-link{" active" if key == active else ""}" href="{href}">{label}</a>'
        for key, href, label in links
    )
    return (
        f'<nav class="topbar">\n'
        f'      <strong>{html.escape(brand_name)}</strong>\n'
        f'      <div class="nav-links">{nav_html}</div>\n'
        f'    </nav>'
    )


def get_sku(config: dict, key: str, default_price: str, default_desc: str = "") -> dict[str, str]:
    """Read unified SKU metadata from config['sku_catalog'] with safe fallbacks."""
    catalog = config.get("sku_catalog") or {}
    entry = catalog.get(key) or {}
    return {
        "price": str(entry.get("price") or default_price),
        "desc": str(entry.get("desc") or default_desc),
        "note": str(entry.get("note") or ""),
    }
