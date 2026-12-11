"""Static HTML SaaS portal and sales landing page generator."""

from __future__ import annotations

from datetime import datetime, timezone
import html
import json
from pathlib import Path

from ruleradar.calculator_builder import build_calculator_page
from ruleradar.gig_kit_builder import build_gig_kit
from ruleradar.models import AnalyzedItem
from ruleradar.notifier import render_daily_digest_markdown
from ruleradar.portfolio_builder import build_portfolio_page
from ruleradar.promo_builder import build_promo_studio
from ruleradar.sources import DEFAULT_SOURCES


def _escape_json_for_script(data: object) -> str:
    """Safely serialize JSON for inline <script> tag embedding."""
    raw = json.dumps(data, ensure_ascii=False)
    return raw.replace("</", "<\\/")


def build_static_site(items: list[AnalyzedItem], config: dict, dist_dir: Path) -> Path:
    """Generate dist/index.html, dist/feed.json, and dist/daily-digest.md."""
    dist_dir.mkdir(parents=True, exist_ok=True)
    generated_at = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M %Z")
    generated_date = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d")

    items_json = [i.model_dump(mode="json") for i in items]
    (dist_dir / "feed.json").write_text(
        json.dumps(items_json, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    digest_md = render_daily_digest_markdown(items, generated_date=generated_date)
    (dist_dir / "daily-digest.md").write_text(digest_md, encoding="utf-8")

    critical_cnt = sum(1 for i in items if i.analysis.severity == "critical")
    warning_cnt = sum(1 for i in items if i.analysis.severity == "warning")
    platforms = sorted({i.platform for i in items})

    brand_name = html.escape(str(config.get("brand_name", "RuleRadar 出海合规哨兵")))
    tagline = html.escape(
        str(
            config.get(
                "tagline",
                "每日自动盯紧 Shopify / Stripe / Amazon SP-API / WooCommerce 官方变更，17:30 准时推送「受影响角色 · 截止日期 · 验证清单」",
            )
        )
    )
    p_trial = config.get("pricing_trial", {})
    p_ind = config.get("pricing_individual", {})
    p_agc = config.get("pricing_agency", {})
    p_custom = config.get("pricing_custom", {})
    qr_image = html.escape(str(config.get("payment_qr_image", "./qr-pay.png")))
    contact_wechat = html.escape(str(config.get("contact_wechat", "RuleRadar_VIP")))
    cta_note = html.escape(str(config.get("cta_note", "支持先试听 3 天群推送，满意再付费。")))
    source_count = len(DEFAULT_SOURCES)

    def _render_features(features: list[str]) -> str:
        return "".join(f"<li>{html.escape(str(f))}</li>" for f in features)

    platform_buttons = "".join(
        f'<button class="filter-btn" data-platform="{html.escape(p)}">{html.escape(p)}</button>'
        for p in platforms
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{brand_name} — 海外独立站与支付平台规则变更监控看板</title>
  <style>
    :root {{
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
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Segoe UI", Roboto, sans-serif;
      background: radial-gradient(circle at top right, #172347 0%, var(--bg) 52%);
      color: var(--text);
      line-height: 1.6;
      min-height: 100vh;
    }}
    a {{ color: #8ab4ff; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .container {{ max-width: 1180px; margin: 0 auto; padding: 28px 20px 80px; }}
    .topbar {{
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
    }}
    .nav-links {{ display: flex; gap: 10px; flex-wrap: wrap; }}
    .nav-link {{
      padding: 7px 14px;
      border-radius: 9px;
      font-size: 14px;
      font-weight: 600;
      color: var(--muted);
      border: 1px solid transparent;
    }}
    .nav-link.active, .nav-link:hover {{
      background: var(--primary-glow);
      color: #fff;
      border-color: rgba(91,140,255,0.4);
      text-decoration: none;
    }}
    .hero {{
      background: linear-gradient(135deg, rgba(91,140,255,0.16), rgba(77,212,172,0.08));
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 28px;
      margin-bottom: 24px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 20px;
      align-items: center;
    }}
    .hero-badge {{
      display: inline-block;
      font-size: 12px;
      font-weight: 600;
      padding: 4px 10px;
      border-radius: 999px;
      background: var(--primary-glow);
      color: #9ec0ff;
      border: 1px solid rgba(91,140,255,0.35);
      margin-bottom: 10px;
    }}
    .hero h1 {{ font-size: 28px; font-weight: 700; letter-spacing: -0.02em; margin-bottom: 8px; }}
    .hero p {{ color: var(--muted); max-width: 720px; font-size: 15px; }}
    .hero-actions {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .btn {{
      cursor: pointer;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      padding: 10px 16px;
      border-radius: 10px;
      font-size: 14px;
      font-weight: 600;
      transition: all 0.15s ease;
    }}
    .btn:hover {{ border-color: var(--primary); transform: translateY(-1px); }}
    .btn-primary {{
      background: linear-gradient(135deg, #4b7bec, #3867d6);
      border-color: #5b8cff;
      color: #fff;
    }}
    .stats-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 14px;
      margin-bottom: 22px;
    }}
    .stat-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px 18px;
    }}
    .stat-label {{ font-size: 12px; color: var(--muted); margin-bottom: 4px; }}
    .stat-value {{ font-size: 26px; font-weight: 700; }}
    .stat-value.critical {{ color: var(--critical); }}
    .stat-value.warning {{ color: var(--warning); }}
    .toolbar {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px;
      margin-bottom: 22px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}
    .filter-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
    }}
    .filter-label {{ font-size: 12px; color: var(--muted); margin-right: 4px; }}
    .filter-btn {{
      cursor: pointer;
      padding: 6px 12px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--muted);
      font-size: 13px;
      transition: 0.15s;
    }}
    .filter-btn.active, .filter-btn:hover {{
      background: var(--primary-glow);
      color: #fff;
      border-color: var(--primary);
    }}
    .search-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }}
    .search-input, .role-select {{
      background: var(--bg);
      border: 1px solid var(--border);
      color: var(--text);
      padding: 9px 14px;
      border-radius: 10px;
      font-size: 14px;
    }}
    .search-input {{ flex: 1; min-width: 240px; }}
    .cards-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
      gap: 16px;
      margin-bottom: 44px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 18px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      transition: border-color 0.15s ease;
    }}
    .card:hover {{ border-color: #465d9c; }}
    .card-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }}
    .pill {{
      font-size: 12px;
      font-weight: 600;
      padding: 3px 9px;
      border-radius: 999px;
    }}
    .sev-critical {{ background: var(--critical-bg); color: var(--critical); border: 1px solid rgba(255,93,108,0.35); }}
    .sev-warning {{ background: var(--warning-bg); color: var(--warning); border: 1px solid rgba(255,184,77,0.35); }}
    .sev-info {{ background: var(--info-bg); color: var(--info); border: 1px solid rgba(77,212,172,0.35); }}
    .platform-pill {{ background: rgba(91,140,255,0.16); color: #9ec0ff; }}
    .date-text {{ font-size: 12px; color: var(--muted); }}
    .card h3 {{ font-size: 17px; line-height: 1.4; }}
    .orig-title {{ font-size: 12px; color: var(--muted); margin-top: -6px; }}
    .meta-box {{
      background: var(--surface-2);
      border-radius: 10px;
      padding: 10px 12px;
      font-size: 13px;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}
    .meta-box strong {{ color: #cbd7ff; }}
    .summary {{ font-size: 14px; color: #dbe3ff; }}
    .checklist {{
      border-top: 1px dashed var(--border);
      padding-top: 10px;
      font-size: 13px;
      color: var(--muted);
    }}
    .checklist ol {{ padding-left: 18px; margin-top: 4px; }}
    .checklist li {{ margin-bottom: 4px; }}
    .card-footer {{
      margin-top: auto;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      padding-top: 8px;
      border-top: 1px solid rgba(255,255,255,0.06);
      font-size: 12px;
    }}
    .tag-list {{ display: flex; gap: 6px; flex-wrap: wrap; }}
    .tag {{ background: var(--bg); border: 1px solid var(--border); padding: 2px 7px; border-radius: 6px; color: var(--muted); }}
    .pricing-section {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 28px;
    }}
    .pricing-section h2 {{ font-size: 22px; margin-bottom: 6px; }}
    .pricing-sub {{ color: var(--muted); font-size: 14px; margin-bottom: 20px; }}
    .pricing-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 18px;
    }}
    .plan-card {{
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 22px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}
    .plan-card.featured {{ border-color: var(--primary); box-shadow: 0 0 0 1px rgba(91,140,255,0.35); }}
    .plan-price {{ font-size: 30px; font-weight: 800; color: #fff; }}
    .plan-card ul {{ padding-left: 18px; color: #dbe3ff; font-size: 14px; display: flex; flex-direction: column; gap: 6px; }}
    .modal-backdrop {{
      display: none;
      position: fixed;
      inset: 0;
      background: rgba(5, 8, 18, 0.78);
      z-index: 100;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }}
    .modal-backdrop.open {{ display: flex; }}
    .modal {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 18px;
      max-width: 560px;
      width: 100%;
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }}
    .feishu-preview {{
      background: #fff;
      color: #1f2329;
      border-radius: 12px;
      overflow: hidden;
      font-size: 13px;
    }}
    .feishu-head {{
      background: #d83931;
      color: #fff;
      padding: 10px 14px;
      font-weight: 700;
    }}
    .feishu-body {{ padding: 14px; display: flex; flex-direction: column; gap: 8px; }}
    .empty-state {{
      grid-column: 1 / -1;
      text-align: center;
      padding: 40px;
      color: var(--muted);
      background: var(--surface);
      border-radius: var(--radius);
      border: 1px dashed var(--border);
    }}
  </style>
</head>
<body>
  <div class="container">
    <nav class="topbar">
      <strong>{brand_name}</strong>
      <div class="nav-links">
        <a class="nav-link active" href="./index.html">📡 合规预警看板</a>
        <a class="nav-link" href="./calculator.html">🧮 独立站毛利&拒付生死线计算器</a>
        <a class="nav-link" href="./portfolio.html">⚡ 24h 极速定制与作品集</a>
      </div>
    </nav>

    <header class="hero">
      <div>
        <span class="hero-badge">100% 官方一手信源 · 每日云端自动巡检</span>
        <h1>{brand_name}</h1>
        <p>{tagline}</p>
      </div>
      <div class="hero-actions">
        <button class="btn" onclick="openPreviewModal()">一键预览飞书/企微告警卡片</button>
        <a class="btn" href="./daily-digest.md" download>下载今日清单 (.md)</a>
        <button class="btn btn-primary" onclick="openSubscribeModal()">开通群自动推送</button>
      </div>
    </header>

    <section class="stats-grid">
      <div class="stat-card">
        <div class="stat-label">监控官方信源</div>
        <div class="stat-value">{source_count} 个</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">已收录合规动态</div>
        <div class="stat-value">{len(items)} 条</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">🔴 紧急必改 (Critical)</div>
        <div class="stat-value critical">{critical_cnt} 条</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">🟡 重点关注 (Warning)</div>
        <div class="stat-value warning">{warning_cnt} 条</div>
      </div>
      <div class="stat-card">
        <div class="stat-label">最近更新时间</div>
        <div class="stat-value" style="font-size: 15px; margin-top: 6px;">{html.escape(generated_at)}</div>
      </div>
    </section>

    <section class="toolbar">
      <div class="filter-row" id="platformFilters">
        <span class="filter-label">平台筛选：</span>
        <button class="filter-btn active" data-platform="ALL">全部平台</button>
        {platform_buttons}
      </div>
      <div class="filter-row" id="severityFilters">
        <span class="filter-label">风险等级：</span>
        <button class="filter-btn active" data-severity="ALL">全部</button>
        <button class="filter-btn" data-severity="critical">🔴 紧急必改</button>
        <button class="filter-btn" data-severity="warning">🟡 重点关注</button>
        <button class="filter-btn" data-severity="info">🔵 常规动态</button>
      </div>
      <div class="search-row">
        <input id="searchInput" class="search-input" type="search" placeholder="搜索关键词（如：checkout、API、PCI、SP-API、Shopify、Stripe...）" />
        <select id="roleSelect" class="role-select">
          <option value="ALL">全部受影响角色</option>
        </select>
      </div>
    </section>

    <main class="cards-grid" id="cardsGrid"></main>

    <section class="pricing-section" id="pricing">
      <h2>订阅企业飞书 / 企业微信自动告警与定制服务</h2>
      <p class="pricing-sub">只采信官方 Changelog / Release 公开一手资料，不碰贵司任何店铺与客户私有数据。{cta_note}</p>
      <div class="pricing-grid" style="grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));">
        <div class="plan-card">
          <span class="hero-badge" style="width: fit-content;">{html.escape(str(p_trial.get("badge", "最快破冰 · 当天开通")))}</span>
          <h3>{html.escape(str(p_trial.get("name", "30天破冰体验卡")))}</h3>
          <div class="plan-price">{html.escape(str(p_trial.get("price", "¥19.9/首月")))}</div>
          <ul>{_render_features(list(p_trial.get("features", ["9 大官方源 30 天群内每日 17:30 推送", "无需店铺账密，发 Webhook 即开通"])))}</ul>
          <button class="btn" onclick="openSubscribeModal('30天破冰体验卡 (¥19.9)')">¥19.9 立即试跑 30 天</button>
        </div>
        <div class="plan-card">
          <span class="hero-badge" style="width: fit-content;">{html.escape(str(p_ind.get("badge", "DTC 卖家首选")))}</span>
          <h3>{html.escape(str(p_ind.get("name", "独立站卖家专业版")))}</h3>
          <div class="plan-price">{html.escape(str(p_ind.get("price", "¥399/年")))}</div>
          <ul>{_render_features(list(p_ind.get("features", [])))}</ul>
          <button class="btn" onclick="openSubscribeModal('独立站卖家专业版 (¥399/年)')">申请 3 天免费试听</button>
        </div>
        <div class="plan-card featured">
          <span class="hero-badge" style="width: fit-content;">{html.escape(str(p_agc.get("badge", "团队 / 服务商首选")))}</span>
          <h3>{html.escape(str(p_agc.get("name", "建站代运营 / ERP 服务商白标版")))}</h3>
          <div class="plan-price">{html.escape(str(p_agc.get("price", "¥1,299/年")))}</div>
          <ul>{_render_features(list(p_agc.get("features", [])))}</ul>
          <button class="btn btn-primary" onclick="openSubscribeModal('建站代运营白标版 (¥1,299/年)')">接入企业飞书/企微群</button>
        </div>
        <div class="plan-card">
          <span class="hero-badge" style="width: fit-content;">{html.escape(str(p_custom.get("badge", "24-48h 交付")))}</span>
          <h3>{html.escape(str(p_custom.get("name", "跨境自动化脚本 / 工具极速定制")))}</h3>
          <div class="plan-price">{html.escape(str(p_custom.get("price", "¥299 起")))}</div>
          <ul>{_render_features(list(p_custom.get("features", ["竞品监控与飞书群机器人", "对账/毛利计算器工具 24h 交付"])))}</ul>
          <button class="btn" onclick="openSubscribeModal('跨境自动化脚本定制 (¥299起)')">发需求评估报价</button>
        </div>
      </div>
    </section>
  </div>

  <div class="modal-backdrop" id="previewModal" onclick="if(event.target===this) closeModal('previewModal')">
    <div class="modal">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <h3>飞书 / 企微群每日 17:30 推送卡片示例</h3>
        <button class="btn" onclick="closeModal('previewModal')">关闭</button>
      </div>
      <div class="feishu-preview" id="feishuPreviewContent"></div>
    </div>
  </div>

  <div class="modal-backdrop" id="subscribeModal" onclick="if(event.target===this) closeModal('subscribeModal')">
    <div class="modal">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <h3 id="subModalTitle">开通 RuleRadar 每日群推送</h3>
        <button class="btn" onclick="closeModal('subscribeModal')">关闭</button>
      </div>
      <p style="font-size:14px;color:var(--muted);">扫码付款或添加顾问微信发送您的 <strong>飞书 / 企微群机器人 Webhook</strong>（或定制需求），即刻开通服务：</p>
      <div id="subQrWrap" style="text-align:center;">
        <img src="{qr_image}" alt="微信/支付宝收款码" onerror="this.style.display='none';document.getElementById('subQrFallback').style.display='block';" style="max-width:200px;border-radius:10px;margin:0 auto;display:block;" />
        <div id="subQrFallback" style="display:none;background:var(--surface-2);border:1px dashed var(--warning);border-radius:10px;padding:10px;font-size:12px;color:#ffe7bf;">
          暂未配置收款码图片，请点击下方按钮复制微信号直接添加开通。
        </div>
      </div>
      <div class="meta-box">
        <div><strong>对接微信：</strong><span id="wxContactId">{contact_wechat}</span></div>
        <div><strong>备注暗号：</strong>RuleRadar（免费领今日 9 大平台合规网页/Markdown清单）</div>
      </div>
      <button class="btn btn-primary" onclick="copyContactWechat()">一键复制微信号</button>
      <p style="font-size:12px;color:var(--muted);">{cta_note}</p>
    </div>
  </div>

  <script>
    const ITEMS = {_escape_json_for_script(items_json)};
    let activePlatform = 'ALL';
    let activeSeverity = 'ALL';
    let activeRole = 'ALL';
    let searchQuery = '';

    const sevLabel = {{
      critical: '🔴 紧急必改',
      warning: '🟡 重点关注',
      info: '🔵 常规动态'
    }};

    function escapeHtml(str) {{
      return String(str || '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
    }}

    function initRoles() {{
      const roleSet = new Set();
      ITEMS.forEach(it => (it.analysis.affected_roles || []).forEach(r => roleSet.add(r)));
      const sel = document.getElementById('roleSelect');
      Array.from(roleSet).forEach(role => {{
        const opt = document.createElement('option');
        opt.value = role;
        opt.textContent = role;
        sel.appendChild(opt);
      }});
    }}

    function renderCards() {{
      const grid = document.getElementById('cardsGrid');
      const filtered = ITEMS.filter(it => {{
        if (activePlatform !== 'ALL' && it.platform !== activePlatform) return false;
        if (activeSeverity !== 'ALL' && it.analysis.severity !== activeSeverity) return false;
        if (activeRole !== 'ALL' && !(it.analysis.affected_roles || []).includes(activeRole)) return false;
        if (searchQuery) {{
          const hay = (it.platform + ' ' + it.title + ' ' + it.analysis.title_zh + ' ' + it.analysis.impact_summary_zh + ' ' + (it.analysis.tags || []).join(' ')).toLowerCase();
          if (!hay.includes(searchQuery)) return false;
        }}
        return true;
      }});

      if (!filtered.length) {{
        grid.innerHTML = '<div class="empty-state">当前筛选条件下暂无规则变更，请尝试切换平台或清空搜索词。</div>';
        return;
      }}

      grid.innerHTML = filtered.map(it => {{
        const a = it.analysis;
        const stepsHtml = (a.verification_steps_zh || []).map(s => `<li>${{escapeHtml(s)}}</li>`).join('');
        const tagsHtml = (a.tags || []).map(t => `<span class="tag">${{escapeHtml(t)}}</span>`).join('');
        const rolesText = (a.affected_roles || []).join(' · ');
        return `
          <article class="card">
            <div class="card-top">
              <div style="display:flex;gap:6px;flex-wrap:wrap;">
                <span class="pill sev-${{escapeHtml(a.severity)}}">${{sevLabel[a.severity] || a.severity}}</span>
                <span class="pill platform-pill">${{escapeHtml(it.platform)}}</span>
              </div>
              <span class="date-text">${{escapeHtml(it.published_at)}}</span>
            </div>
            <h3>${{escapeHtml(a.title_zh)}}</h3>
            <div class="orig-title">${{escapeHtml(it.title)}}</div>
            <div class="meta-box">
              <div><strong>受影响角色：</strong>${{escapeHtml(rolesText)}}</div>
              <div><strong>关键节点：</strong>${{escapeHtml(a.deadline)}}</div>
            </div>
            <p class="summary">${{escapeHtml(a.impact_summary_zh)}}</p>
            <div class="checklist">
              <strong>三步验证清单：</strong>
              <ol>${{stepsHtml}}</ol>
            </div>
            <div class="card-footer">
              <div class="tag-list">${{tagsHtml}}</div>
              <a href="${{escapeHtml(it.link)}}" target="_blank" rel="noopener">查看官方原文 ↗</a>
            </div>
          </article>
        `;
      }}).join('');
    }}

    function openPreviewModal() {{
      const top = ITEMS.filter(i => i.analysis.severity !== 'info').slice(0, 3);
      const list = top.length ? top : ITEMS.slice(0, 3);
      const bodyHtml = list.map(i => `
        <div style="border-bottom:1px solid #eee;padding-bottom:6px;">
          <div><strong>[${{escapeHtml(i.platform)}}] ${{escapeHtml(i.analysis.title_zh)}}</strong></div>
          <div style="color:#646a73;">节点：${{escapeHtml(i.analysis.deadline)}} | 角色：${{escapeHtml((i.analysis.affected_roles||[]).join('、'))}}</div>
          <div>排查：${{escapeHtml((i.analysis.verification_steps_zh||[])[0] || '')}}</div>
        </div>
      `).join('');
      document.getElementById('feishuPreviewContent').innerHTML = `
        <div class="feishu-head">RuleRadar 出海合规哨兵 · 每日 17:30 预警</div>
        <div class="feishu-body">
          ${{bodyHtml}}
          <div style="color:#3370ff;font-weight:600;">[打开完整合规看板] · [导出今日客户周报]</div>
        </div>
      `;
      document.getElementById('previewModal').classList.add('open');
    }}

    function openSubscribeModal(planName) {{
      if (planName) {{
        document.getElementById('subModalTitle').textContent = '开通：' + planName;
      }}
      document.getElementById('subscribeModal').classList.add('open');
    }}

    function closeModal(id) {{
      document.getElementById(id).classList.remove('open');
    }}

    function copyTextWithFallback(text, successMsg) {{
      if (navigator.clipboard && window.isSecureContext) {{
        navigator.clipboard.writeText(text).then(
          () => alert(successMsg),
          () => fallbackExecCopy(text, successMsg)
        );
      }} else {{
        fallbackExecCopy(text, successMsg);
      }}
    }}
    function fallbackExecCopy(text, successMsg) {{
      try {{
        const ta = document.createElement('textarea');
        ta.value = text;
        ta.style.position = 'fixed';
        ta.style.left = '-9999px';
        document.body.appendChild(ta);
        ta.focus();
        ta.select();
        const ok = document.execCommand('copy');
        document.body.removeChild(ta);
        if (ok) {{
          alert(successMsg);
          return;
        }}
      }} catch (e) {{}}
      window.prompt('当前浏览器限制自动复制，请长按全选下方微信号：', text);
    }}

    function copyContactWechat() {{
      const txt = document.getElementById('wxContactId').textContent;
      copyTextWithFallback(txt, '已复制微信号：' + txt);
    }}

    document.querySelectorAll('#platformFilters .filter-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('#platformFilters .filter-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        activePlatform = btn.dataset.platform;
        renderCards();
      }});
    }});

    document.querySelectorAll('#severityFilters .filter-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('#severityFilters .filter-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        activeSeverity = btn.dataset.severity;
        renderCards();
      }});
    }});

    document.getElementById('searchInput').addEventListener('input', e => {{
      searchQuery = e.target.value.trim().toLowerCase();
      renderCards();
    }});

    document.getElementById('roleSelect').addEventListener('change', e => {{
      activeRole = e.target.value;
      renderCards();
    }});

    initRoles();
    renderCards();
  </script>
</body>
</html>
"""
    out_html = dist_dir / "index.html"
    out_html.write_text(html_doc, encoding="utf-8")
    build_calculator_page(config=config, dist_dir=dist_dir)
    build_portfolio_page(config=config, dist_dir=dist_dir)
    owner_dir = dist_dir.parent / "owner"
    build_promo_studio(items=items, config=config, owner_dir=owner_dir)
    build_gig_kit(config=config, owner_dir=owner_dir)
    return out_html
