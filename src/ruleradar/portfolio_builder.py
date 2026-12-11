"""Client-facing developer portfolio & 24h rapid-custom quote storefront (dist/portfolio.html)."""

from __future__ import annotations

import html
from pathlib import Path

from ruleradar.html_common import CLIPBOARD_JS, COMMON_CSS, get_sku, render_topbar


def build_portfolio_page(config: dict, dist_dir: Path) -> Path:
    """Generate dist/portfolio.html showcasing live demos and unified config.json SKUs."""
    dist_dir.mkdir(parents=True, exist_ok=True)
    raw_brand = str(config.get("brand_name", "RuleRadar 出海合规哨兵"))
    brand_name = html.escape(raw_brand)
    contact_wechat = html.escape(str(config.get("contact_wechat", "RuleRadar_VIP")))
    qr_image = html.escape(str(config.get("payment_qr_image", "./qr-pay.png")))
    cta_note = html.escape(
        str(config.get("cta_note", "先出可运行 Demo 录屏确认效果再付款，不画饼、不乱加价。"))
    )

    p_agency = html.escape(str((config.get("pricing_agency") or {}).get("price", "¥1,299/年")))
    sku_visual = get_sku(config, "visual_pack", "¥99/套")
    sku_report = get_sku(config, "report_199", "¥199/份")
    sku_299 = get_sku(config, "custom_299", "¥299 一口价")
    sku_599 = get_sku(config, "custom_599", "¥599 一口价")

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>24h 极速定制与作品集 — {brand_name}</title>
  <style>
    {COMMON_CSS}
    .hero {{
      background: linear-gradient(135deg, rgba(91,140,255,0.16), rgba(77,212,172,0.08));
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 28px;
      margin-bottom: 26px;
    }}
    .hero h1 {{ font-size: 28px; margin-bottom: 8px; }}
    .hero p {{ color: var(--muted); font-size: 15px; max-width: 760px; }}
    .section-title {{ font-size: 20px; margin-bottom: 14px; }}
    .grid-2 {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 18px;
      margin-bottom: 30px;
    }}
    .grid-3 {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 18px;
      margin-bottom: 30px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 20px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .card.featured {{ border-color: var(--primary); box-shadow: 0 0 0 1px rgba(91,140,255,0.3); }}
    .badge {{
      display: inline-block;
      width: fit-content;
      font-size: 12px;
      font-weight: 700;
      padding: 3px 10px;
      border-radius: 999px;
      background: var(--primary-glow);
      color: #9ec0ff;
    }}
    .price {{ font-size: 28px; font-weight: 800; color: #fff; }}
    .card ul {{ padding-left: 18px; color: #dbe3ff; font-size: 14px; display: flex; flex-direction: column; gap: 6px; }}
    .card .btn {{ margin-top: auto; }}
  </style>
</head>
<body>
  <div class="container">
    {render_topbar(raw_brand, "portfolio")}

    <header class="hero">
      <span class="badge">先跑出可验证 Demo 录屏 · 满意再付款 · 交付完整源码</span>
      <h1>跨境独立站 / 外贸自动化工具 & AI 商拍素材 24h 极速交付</h1>
      <p>拒绝冗长外包扯皮。我们用自动化与多模态工程栈，帮跨境卖家与代运营团队在 24 小时内解决「竞品监控、对账表格清洗、毛利工具开发、英文展示短视频」四大高频刚需。</p>
    </header>

    <h2 class="section-title">一、在线可点开实测的代表作（即刻验收实力）</h2>
    <section class="grid-2">
      <div class="card">
        <span class="badge">线上实时运行作品 #01</span>
        <h3>9 源跨境平台官方合规哨兵 + 飞书/企微群机器人</h3>
        <p style="font-size:14px;color:var(--muted);">自动抓取 Shopify / Stripe / PayPal / WooCommerce / Amazon SP-API / Cloudflare 一手更新，AI 研判影响角色、截止时间与三步排查动作并定时推群。</p>
        <a class="btn" href="./index.html">打开实测看板 ↗</a>
      </div>
      <div class="card">
        <span class="badge">线上实时运行作品 #02</span>
        <h3>跨境独立站真实毛利 · ROAS 生死线 · 拒付风控计算器</h3>
        <p style="font-size:14px;color:var(--muted);">单文件零依赖前端工具，精准计算平台抽佣、支付换汇损耗、$15/笔拒付罚金与保本 ROAS，并支持一键导出 Markdown 诊断书。</p>
        <a class="btn" href="./calculator.html">在线试用计算器 ↗</a>
      </div>
    </section>

    <h2 class="section-title">二、一口价透明接单菜单（单一数据源统一报价 · 24 小时交付）</h2>
    <section class="grid-3">
      <div class="card">
        <span class="badge">多模态素材 · 先看水印小样</span>
        <h3>英文产品宣传短视频 + 配音 / 4K透明抠图套组</h3>
        <div class="price">{html.escape(sku_visual['price'])}</div>
        <ul>
          <li>{html.escape(sku_visual['desc'])}</li>
          <li>先出 720P 带水印预览图/样片确认主体不变形</li>
          <li>适配 TikTok / Reels / 独立站首屏动效展示</li>
        </ul>
        <button class="btn" onclick="openQuoteModal('英文产品短视频/商拍素材 ({html.escape(sku_visual['price'])})')">发产品图打样</button>
      </div>

      <div class="card">
        <span class="badge">一手英文深研 · 24h交付</span>
        <h3>海外竞品 / 细分品类 / 平台合规深度调研报告</h3>
        <div class="price">{html.escape(sku_report['price'])}</div>
        <ul>
          <li>{html.escape(sku_report['desc'])}</li>
          <li>全部附带一手英文官方或原文参考链接，杜绝空话编造</li>
          <li>交付 Markdown + 网页版可检索简报</li>
        </ul>
        <button class="btn" onclick="openQuoteModal('海外竞品/合规深度调研报告 ({html.escape(sku_report['price'])})')">提交调研主题</button>
      </div>

      <div class="card featured">
        <span class="badge">最高频爆款 · 一口价</span>
        <h3>单源监控爬虫 + 飞书/企微群自动告警脚本</h3>
        <div class="price">{html.escape(sku_299['price'])}</div>
        <ul>
          <li>{html.escape(sku_299['desc'])}</li>
          <li>剥离动态脚本杂讯并先验证推群成功率</li>
          <li>先看跑通录屏再确认收款，交付完整 Python 源码</li>
        </ul>
        <button class="btn btn-primary" onclick="openQuoteModal('单源监控与群告警脚本 ({html.escape(sku_299['price'])})')">10分钟评估需求</button>
      </div>

      <div class="card featured">
        <span class="badge">财务/运营减负 · 一口价</span>
        <h3>多表财务对账清洗 / 定制 Web 计算器工具</h3>
        <div class="price">{html.escape(sku_599['price'])}</div>
        <ul>
          <li>{html.escape(sku_599['desc'])}</li>
          <li>支持 GBK/UTF-8 自动适配、自定义列名与货币符号容错</li>
          <li>先用脱敏样本跑出结果录屏验收，再付全款交源码</li>
        </ul>
        <button class="btn btn-primary" onclick="openQuoteModal('多表自动对账/Web工具定制 ({html.escape(sku_599['price'])})')">发脱敏字段评估</button>
      </div>

      <div class="card">
        <span class="badge">早鸟前5席 · 原价 ¥2,499/年</span>
        <h3>RuleRadar 建站服务商白标合规哨兵</h3>
        <div class="price">{p_agency}</div>
        <ul>
          <li>直连贵司或客户飞书/企微群（包 3 分钟远程代配）</li>
          <li>每天 17:30 仅增量推送最新高危更新与排查话术</li>
          <li>附带周报导出，帮你给大客户多一项高价值运维交付</li>
        </ul>
        <button class="btn" onclick="openQuoteModal('RuleRadar 白标合规哨兵 ({p_agency})')">开通企业群推送</button>
      </div>
    </section>
  </div>

  <div class="modal-backdrop" id="quoteModal" onclick="if(event.target===this) closeQuoteModal()">
    <div class="modal">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <h3 id="quoteTitle">预约 24h 极速定制</h3>
        <button class="btn" style="margin-top:0;padding:6px 12px;" onclick="closeQuoteModal()">关闭</button>
      </div>
      <div style="text-align:center;">
        <img src="{qr_image}" alt="收款二维码" onerror="this.style.display='none';document.getElementById('quoteQrFallback').style.display='block';" style="max-width:200px;border-radius:10px;margin:0 auto;display:block;" />
        <div id="quoteQrFallback" style="display:none;background:var(--surface-2);border:1px dashed var(--warning);border-radius:10px;padding:10px;font-size:12px;color:#ffe7bf;">
          暂未上传收款码图片，请点击下方按钮复制微信号直接发需求评估。
        </div>
      </div>
      <div class="meta-box">
        <div><strong>对接微信号：</strong><span id="quoteWxId">{contact_wechat}</span></div>
        <div><strong>沟通捷径：</strong>直接发「目标网址/脱敏表格列头/想实现的效果」，10分钟出可行性答复</div>
        <div style="color:var(--muted);">{cta_note}</div>
      </div>
      <button class="btn btn-primary" onclick="copyQuoteWechat()">一键复制微信号</button>
    </div>
  </div>

  <script>
    {CLIPBOARD_JS}
    function openQuoteModal(title) {{
      if (title) document.getElementById('quoteTitle').textContent = title;
      document.getElementById('quoteModal').classList.add('open');
    }}
    function closeQuoteModal() {{
      document.getElementById('quoteModal').classList.remove('open');
    }}
    function copyQuoteWechat() {{
      const txt = document.getElementById('quoteWxId').textContent;
      copyTextWithFallback(txt, '已复制微信号：' + txt);
    }}
  </script>
</body>
</html>
"""
    out_path = dist_dir / "portfolio.html"
    out_path.write_text(doc, encoding="utf-8")
    return out_path
