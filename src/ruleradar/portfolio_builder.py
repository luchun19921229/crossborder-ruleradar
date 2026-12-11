"""Client-facing developer portfolio & 24h rapid-custom quote storefront (dist/portfolio.html)."""

from __future__ import annotations

import html
from pathlib import Path


def build_portfolio_page(config: dict, dist_dir: Path) -> Path:
    """Generate dist/portfolio.html showcasing live demos and fixed-price 24h custom SKUs."""
    dist_dir.mkdir(parents=True, exist_ok=True)
    brand_name = html.escape(str(config.get("brand_name", "RuleRadar 出海合规哨兵")))
    contact_wechat = html.escape(str(config.get("contact_wechat", "RuleRadar_VIP")))
    qr_image = html.escape(str(config.get("payment_qr_image", "./qr-pay.png")))
    cta_note = html.escape(
        str(config.get("cta_note", "先出可运行 Demo 录屏确认效果再付款，不画饼、不乱加价。"))
    )

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>24h 极速定制与作品集 — {brand_name}</title>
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
      --info: #4dd4ac;
      --warning: #ffb84d;
      --radius: 14px;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Segoe UI", sans-serif;
      background: radial-gradient(circle at top right, #172347 0%, var(--bg) 52%);
      color: var(--text);
      line-height: 1.6;
      min-height: 100vh;
    }}
    a {{ color: #8ab4ff; text-decoration: none; }}
    .container {{ max-width: 1180px; margin: 0 auto; padding: 22px 20px 80px; }}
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
    }}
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
    .btn {{
      cursor: pointer;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      padding: 10px 16px;
      border-radius: 10px;
      font-size: 14px;
      font-weight: 600;
      text-align: center;
      margin-top: auto;
    }}
    .btn-primary {{
      background: linear-gradient(135deg, #4b7bec, #3867d6);
      border-color: #5b8cff;
      color: #fff;
    }}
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
      max-width: 520px;
      width: 100%;
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }}
    .meta-box {{
      background: var(--surface-2);
      border-radius: 10px;
      padding: 12px;
      font-size: 13px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
  </style>
</head>
<body>
  <div class="container">
    <nav class="topbar">
      <strong>{brand_name}</strong>
      <div class="nav-links">
        <a class="nav-link" href="./index.html">📡 合规预警看板</a>
        <a class="nav-link" href="./calculator.html">🧮 独立站毛利&拒付生死线计算器</a>
        <a class="nav-link active" href="./portfolio.html">⚡ 24h 极速定制与作品集</a>
      </div>
    </nav>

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

    <h2 class="section-title">二、一口价透明接单菜单（24 小时极速交付）</h2>
    <section class="grid-3">
      <div class="card">
        <span class="badge">多模态素材 · 10分钟打样</span>
        <h3>英文产品宣传短视频 + 配音 / 8K透明抠图</h3>
        <div class="price">¥99 / ¥199</div>
        <ul>
          <li>¥99：15秒电影级英文场景产品短视频 + 自然人声配音</li>
          <li>¥199：3条多镜头短视频 + 5张 4K 电商场景图/透明PNG抠图</li>
          <li>适配 TikTok / Reels / 独立站首屏动效展示</li>
        </ul>
        <button class="btn" onclick="openQuoteModal('英文产品短视频/商拍素材 (¥99/¥199)')">发产品图打样</button>
      </div>

      <div class="card">
        <span class="badge">一手英文深研 · 24h交付</span>
        <h3>海外竞品 / 细分品类 / 平台合规深度调研报告</h3>
        <div class="price">¥199 / 份</div>
        <ul>
          <li>针对指定海外独立站竞品、定价策略或平台新规出深度研报</li>
          <li>全部附带一手英文官方或原文参考链接，杜绝空话编造</li>
          <li>交付 Markdown + 网页版可检索简报</li>
        </ul>
        <button class="btn" onclick="openQuoteModal('海外竞品/合规深度调研报告 (¥199)')">提交调研主题</button>
      </div>

      <div class="card featured">
        <span class="badge">最高频爆款 · 一口价</span>
        <h3>单源监控爬虫 + 飞书/企微群自动告警脚本</h3>
        <div class="price">¥299 一口价</div>
        <ul>
          <li>盯紧指定竞品价格、库存、上新或海外公告页面变动</li>
          <li>内置去重对比与飞书/企业微信群自动告警推送</li>
          <li>先看跑通录屏再确认收款，交付完整 Python 源码</li>
        </ul>
        <button class="btn btn-primary" onclick="openQuoteModal('单源监控与群告警脚本 (¥299一口价)')">10分钟评估需求</button>
      </div>

      <div class="card featured">
        <span class="badge">财务/运营减负 · 一口价</span>
        <h3>多表财务对账清洗 / 定制 Web 计算器工具</h3>
        <div class="price">¥599 一口价</div>
        <ul>
          <li>自动比对店铺订单表 vs Stripe/PayPal 流水，秒出差异表</li>
          <li>或按贵司业务公式定制专属网页端报价/毛利计算器</li>
          <li>先用脱敏样本跑出结果录屏验收，再付全款交源码</li>
        </ul>
        <button class="btn btn-primary" onclick="openQuoteModal('多表自动对账/Web工具定制 (¥599一口价)')">发脱敏字段评估</button>
      </div>

      <div class="card">
        <span class="badge">早鸟前5席 · 原价 ¥2,499/年</span>
        <h3>RuleRadar 建站服务商白标合规哨兵</h3>
        <div class="price">¥1,299 / 年</div>
        <ul>
          <li>直连贵司或客户飞书/企微群（包 3 分钟远程代配）</li>
          <li>每天 17:30 准时推 9 大跨境平台高危更新与排查话术</li>
          <li>附带周报导出，帮你给大客户多一项高价值运维交付</li>
        </ul>
        <button class="btn" onclick="openQuoteModal('RuleRadar 白标合规哨兵 (¥1,299/年)')">开通企业群推送</button>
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
