"""Viral lead-magnet web tool: Cross-border net margin & chargeback survival calculator."""

from __future__ import annotations

import html
from pathlib import Path


def build_calculator_page(config: dict, dist_dir: Path) -> Path:
    """Generate dist/calculator.html with live margin, ROAS break-even, and chargeback alerts."""
    dist_dir.mkdir(parents=True, exist_ok=True)
    brand_name = html.escape(str(config.get("brand_name", "RuleRadar 出海合规哨兵")))
    contact_wechat = html.escape(str(config.get("contact_wechat", "RuleRadar_VIP")))
    qr_image = html.escape(str(config.get("payment_qr_image", "./qr-pay.png")))
    cta_note = html.escape(str(config.get("cta_note", "支持先免费试听 3 天贵司群推送，满意再付费。")))

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>独立站真实净利、ROAS 生死线与拒付风控计算器 — {brand_name}</title>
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
      padding: 24px 28px;
      margin-bottom: 22px;
    }}
    .hero h1 {{ font-size: 26px; margin-bottom: 8px; }}
    .hero p {{ color: var(--muted); font-size: 14px; }}
    .grid-main {{
      display: grid;
      grid-template-columns: minmax(320px, 1.05fr) minmax(320px, 1fr);
      gap: 20px;
      margin-bottom: 28px;
    }}
    @media (max-width: 860px) {{
      .grid-main {{ grid-template-columns: 1fr; }}
    }}
    .panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 22px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }}
    .panel h2 {{ font-size: 18px; border-bottom: 1px solid var(--border); padding-bottom: 10px; }}
    .form-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 12px;
    }}
    .field {{ display: flex; flex-direction: column; gap: 5px; }}
    .field label {{ font-size: 12px; color: var(--muted); font-weight: 600; }}
    .field input, .field select {{
      background: var(--bg);
      border: 1px solid var(--border);
      color: var(--text);
      padding: 9px 12px;
      border-radius: 10px;
      font-size: 14px;
    }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 12px;
    }}
    .kpi-box {{
      background: var(--surface-2);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 14px;
    }}
    .kpi-label {{ font-size: 12px; color: var(--muted); }}
    .kpi-val {{ font-size: 24px; font-weight: 800; margin-top: 2px; }}
    .kpi-sub {{ font-size: 12px; color: var(--muted); }}
    .good {{ color: var(--info); }}
    .warn {{ color: var(--warning); }}
    .bad {{ color: var(--critical); }}
    .alert-box {{
      border-radius: 12px;
      padding: 12px 14px;
      font-size: 13px;
      border: 1px solid;
    }}
    .alert-critical {{ background: var(--critical-bg); border-color: rgba(255,93,108,0.45); color: #ffd4d8; }}
    .alert-warning {{ background: var(--warning-bg); border-color: rgba(255,184,77,0.45); color: #ffe7bf; }}
    .alert-ok {{ background: var(--info-bg); border-color: rgba(77,212,172,0.45); color: #ccf7ea; }}
    .bar-wrap {{
      height: 16px;
      background: var(--bg);
      border-radius: 999px;
      overflow: hidden;
      display: flex;
      border: 1px solid var(--border);
    }}
    .bar-seg {{ height: 100%; transition: width 0.2s ease; }}
    .breakdown {{ display: flex; flex-direction: column; gap: 6px; font-size: 13px; }}
    .bk-row {{ display: flex; justify-content: space-between; border-bottom: 1px dashed rgba(255,255,255,0.08); padding-bottom: 4px; }}
    .btn {{
      cursor: pointer;
      border: 1px solid var(--border);
      background: var(--surface-2);
      color: var(--text);
      padding: 10px 16px;
      border-radius: 10px;
      font-size: 14px;
      font-weight: 600;
    }}
    .btn-primary {{
      background: linear-gradient(135deg, #4b7bec, #3867d6);
      border-color: #5b8cff;
      color: #fff;
    }}
    .cta-banner {{
      background: linear-gradient(135deg, rgba(91,140,255,0.14), rgba(255,184,77,0.1));
      border: 1px solid var(--primary);
      border-radius: 18px;
      padding: 24px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 18px;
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
        <a class="nav-link active" href="./calculator.html">🧮 独立站毛利&拒付生死线计算器</a>
        <a class="nav-link" href="./portfolio.html">⚡ 24h 极速定制与作品集</a>
      </div>
    </nav>

    <section class="hero">
      <h1>跨境独立站「真实到手净利 · ROAS 生死线 · 拒付风控」计算器</h1>
      <p>把 Shopify 第三方抽佣、Stripe/PayPal 跨境汇率损耗、退货率与 $15/笔拒付罚金全部算清，避免表面 ROAS 达标却暗中亏钱或触发支付冻结。</p>
    </section>

    <div class="grid-main">
      <section class="panel">
        <h2>1. 输入单品与收单参数</h2>
        <div class="form-grid">
          <div class="field">
            <label for="aov">商品客单价 AOV ($ USD)</label>
            <input id="aov" type="number" step="0.1" value="69" />
          </div>
          <div class="field">
            <label for="cogs">采购 + 包装 + 跨境物流 ($ USD)</label>
            <input id="cogs" type="number" step="0.1" value="21" />
          </div>
          <div class="field">
            <label for="cpa">单单广告获客成本 CPA ($ USD)</label>
            <input id="cpa" type="number" step="0.1" value="22" />
          </div>
          <div class="field">
            <label for="fx">结算汇率 (USD → CNY)</label>
            <input id="fx" type="number" step="0.01" value="7.25" />
          </div>
          <div class="field">
            <label for="platformFee">建站平台抽佣（未用原生支付）</label>
            <select id="platformFee">
              <option value="0.02">Shopify Basic (第三方网关 2.0%)</option>
              <option value="0.01">Shopify Grow (第三方网关 1.0%)</option>
              <option value="0.006">Shopify Advanced (0.6%)</option>
              <option value="0.002">Shopify Plus (0.2%)</option>
              <option value="0">WooCommerce / 自建站 (0%)</option>
            </select>
          </div>
          <div class="field">
            <label for="gateway">收单通道费率结构</label>
            <select id="gateway">
              <option value="0.044,0.30">Stripe 跨境全含 (约 4.4% + $0.30)</option>
              <option value="0.059,0.30">PayPal 跨境商用+提现损耗 (约 5.9% + $0.30)</option>
              <option value="0.029,0.30">Shopify Payments 本土号 (2.9% + $0.30)</option>
            </select>
          </div>
          <div class="field">
            <label for="refundRate">退货退款率 (%)</label>
            <input id="refundRate" type="number" step="0.1" value="4.0" />
          </div>
          <div class="field">
            <label for="cbRate">拒付争议率 Chargeback (%)</label>
            <input id="cbRate" type="number" step="0.05" value="0.6" />
          </div>
          <div class="field">
            <label for="taxReserve">预留关税/VAT 补贴 (%)</label>
            <input id="taxReserve" type="number" step="0.1" value="0" />
          </div>
        </div>
      </section>

      <section class="panel">
        <h2>2. 真实财务诊断结果</h2>
        <div class="kpi-grid">
          <div class="kpi-box">
            <div class="kpi-label">单单真实到手净利</div>
            <div class="kpi-val" id="netUsd">$0.00</div>
            <div class="kpi-sub" id="netCny">约 ¥0.00 / 单</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-label">真实净利率</div>
            <div class="kpi-val" id="netMargin">0.0%</div>
            <div class="kpi-sub" id="actualRoas">当前投放 ROAS: 0.00</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-label">盈亏平衡 ROAS 生死线</div>
            <div class="kpi-val warn" id="breakEvenRoas">0.00</div>
            <div class="kpi-sub" id="maxCpa">最高可承受 CPA: $0.00</div>
          </div>
          <div class="kpi-box">
            <div class="kpi-label">隐形扣费与风控损耗/单</div>
            <div class="kpi-val" id="hiddenCost">$0.00</div>
            <div class="kpi-sub">含抽佣+退款+拒付 $15 均摊</div>
          </div>
        </div>

        <div id="riskAlert" class="alert-box alert-ok"></div>

        <div>
          <div style="font-size:12px;color:var(--muted);margin-bottom:6px;">每单现金流去向拆解</div>
          <div class="bar-wrap" id="costBar"></div>
        </div>

        <div class="breakdown" id="breakdownList"></div>

        <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:4px;">
          <button class="btn btn-primary" onclick="downloadReport()">导出单品测算诊断书 (.md)</button>
          <button class="btn" onclick="openQrModal('定制自动化算账/监控脚本 (¥299起)')">定制我司专属财务/ERP脚本</button>
        </div>
      </section>
    </div>

    <section class="cta-banner">
      <div style="max-width:680px;">
        <h3 style="font-size:20px;margin-bottom:6px;">想每天 17:30 自动收到 Shopify / Stripe / PayPal 最新费率、风控与 API 变动告警？</h3>
        <p style="font-size:14px;color:var(--muted);">最低 <strong>¥19.9 体验 30 天群推送</strong>；需要帮你定制「全店 SKU 自动毛利巡检 / 竞品监控 / 飞书财务日报」脚本？<strong>¥299 起 24 小时交付</strong>。</p>
      </div>
      <div style="display:flex;gap:10px;flex-wrap:wrap;">
        <button class="btn" onclick="openQrModal('30天破冰体验卡 (¥19.9)')">¥19.9 开通 30 天群告警</button>
        <button class="btn btn-primary" onclick="openQrModal('跨境自动化脚本定制 (¥299起)')">联系定制脚本 / 扫码付款</button>
      </div>
    </section>
  </div>

  <div class="modal-backdrop" id="qrModal" onclick="if(event.target===this) closeQrModal()">
    <div class="modal">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <h3 id="qrModalTitle">微信扫码 / 添加顾问开通</h3>
        <button class="btn" onclick="closeQrModal()">关闭</button>
      </div>
      <div id="qrWrap" style="text-align:center;">
        <img id="qrImg" src="{qr_image}" alt="收款二维码" onerror="this.style.display='none';document.getElementById('qrFallback').style.display='block';" style="max-width:210px;border-radius:12px;margin:0 auto;display:block;" />
        <div id="qrFallback" style="display:none;background:var(--surface-2);border:1px dashed var(--warning);border-radius:10px;padding:10px;font-size:12px;color:#ffe7bf;">
          暂未上传收款二维码图片，请直接点击下方按钮复制微信号添加开通。
        </div>
      </div>
      <div class="meta-box">
        <div><strong>对接微信号：</strong><span id="wxIdText">{contact_wechat}</span></div>
        <div><strong>备注暗号：</strong>RuleRadar 计算器（免费领今日 9 大平台合规清单）</div>
        <div style="color:var(--muted);">{cta_note}</div>
      </div>
      <button class="btn btn-primary" onclick="copyWechat()">一键复制微信号</button>
    </div>
  </div>

  <script>
    const inputs = ['aov', 'cogs', 'cpa', 'fx', 'platformFee', 'gateway', 'refundRate', 'cbRate', 'taxReserve'];
    let lastReportMd = '';

    function calc() {{
      const aov = Math.max(0.01, parseFloat(document.getElementById('aov').value) || 0);
      const cogs = Math.max(0, parseFloat(document.getElementById('cogs').value) || 0);
      const cpa = Math.max(0, parseFloat(document.getElementById('cpa').value) || 0);
      const fx = Math.max(1, parseFloat(document.getElementById('fx').value) || 7.25);
      const platformPct = parseFloat(document.getElementById('platformFee').value) || 0;
      const [gwPct, gwFixed] = document.getElementById('gateway').value.split(',').map(Number);
      const refundPct = Math.max(0, parseFloat(document.getElementById('refundRate').value) || 0) / 100;
      const cbPct = Math.max(0, parseFloat(document.getElementById('cbRate').value) || 0) / 100;
      const taxPct = Math.max(0, parseFloat(document.getElementById('taxReserve').value) || 0) / 100;

      const feePlatform = aov * platformPct;
      const feeGateway = aov * gwPct + gwFixed;
      const feeRefund = aov * refundPct;
      const feeChargeback = aov * cbPct + (cbPct * 15.0);
      const feeTax = aov * taxPct;
      const hiddenTotal = feePlatform + feeGateway + feeRefund + feeChargeback + feeTax;

      const contribBeforeAds = aov - cogs - hiddenTotal;
      const netProfit = contribBeforeAds - cpa;
      const netMarginPct = (netProfit / aov) * 100;
      const breakEvenRoas = contribBeforeAds > 0.01 ? (aov / contribBeforeAds) : 99.9;
      const actualRoas = cpa > 0.01 ? (aov / cpa) : 0;

      const netUsdEl = document.getElementById('netUsd');
      netUsdEl.textContent = (netProfit >= 0 ? '$' : '-$') + Math.abs(netProfit).toFixed(2);
      netUsdEl.className = 'kpi-val ' + (netProfit > 5 ? 'good' : (netProfit >= 0 ? 'warn' : 'bad'));

      document.getElementById('netCny').textContent = '约 ¥' + (netProfit * fx).toFixed(2) + ' / 单';
      const marginEl = document.getElementById('netMargin');
      marginEl.textContent = netMarginPct.toFixed(1) + '%';
      marginEl.className = 'kpi-val ' + (netMarginPct >= 15 ? 'good' : (netMarginPct >= 0 ? 'warn' : 'bad'));

      document.getElementById('actualRoas').textContent = '当前投放 ROAS: ' + actualRoas.toFixed(2);
      document.getElementById('breakEvenRoas').textContent = contribBeforeAds > 0.01 ? breakEvenRoas.toFixed(2) : '无法回本';
      document.getElementById('maxCpa').textContent = '最高可承受 CPA: $' + Math.max(0, contribBeforeAds).toFixed(2);
      document.getElementById('hiddenCost').textContent = '$' + hiddenTotal.toFixed(2);

      const alertBox = document.getElementById('riskAlert');
      if (cbPct * 100 >= 0.75) {{
        alertBox.className = 'alert-box alert-critical';
        alertBox.innerHTML = '🔴 <strong>拒付风控红线告警：</strong>当前拒付率 ' + (cbPct * 100).toFixed(2) + '% 已逼近或突破 Stripe / PayPal 行业监管阈值（0.75%–1.0%），极易触发滚动保证金冻结或封号！';
      }} else if (netProfit < 0) {{
        alertBox.className = 'alert-box alert-warning';
        alertBox.innerHTML = '🟡 <strong>现金流倒挂提醒：</strong>单单净亏 $' + Math.abs(netProfit).toFixed(2) + '，必须将 ROAS 拉高至 ' + breakEvenRoas.toFixed(2) + ' 以上或降低网关与退货损耗。';
      }} else {{
        alertBox.className = 'alert-box alert-ok';
        alertBox.innerHTML = '🟢 <strong>财务模型健康：</strong>扣除全部隐形抽佣与退货拒付后，每单净赚 ¥' + (netProfit * fx).toFixed(2) + '，拒付率处于安全区。';
      }}

      const cogsPct = Math.min(100, (cogs / aov) * 100);
      const hidPct = Math.min(100 - cogsPct, (hiddenTotal / aov) * 100);
      const cpaPct = Math.min(100 - cogsPct - hidPct, (cpa / aov) * 100);
      const profPct = Math.max(0, 100 - cogsPct - hidPct - cpaPct);
      document.getElementById('costBar').innerHTML =
        `<div class="bar-seg" style="width:${{cogsPct}}%;background:#5b8cff" title="货物流成本"></div>` +
        `<div class="bar-seg" style="width:${{hidPct}}%;background:#ffb84d" title="抽佣与退货拒付"></div>` +
        `<div class="bar-seg" style="width:${{cpaPct}}%;background:#ff5d6c" title="广告CPA"></div>` +
        `<div class="bar-seg" style="width:${{profPct}}%;background:#4dd4ac" title="真实净利"></div>`;

      document.getElementById('breakdownList').innerHTML = `
        <div class="bk-row"><span>商品+物流成本</span><span>$${{cogs.toFixed(2)}} (${{(cogs/aov*100).toFixed(1)}}%)</span></div>
        <div class="bk-row"><span>平台抽佣 + 收单手续费</span><span>$${{(feePlatform+feeGateway).toFixed(2)}}</span></div>
        <div class="bk-row"><span>退货 + 拒付均摊 ($15/笔罚金) + 税备</span><span>$${{(feeRefund+feeChargeback+feeTax).toFixed(2)}}</span></div>
        <div class="bk-row"><span>广告获客 CPA</span><span>$${{cpa.toFixed(2)}}</span></div>
        <div class="bk-row"><strong>单单真实净利润</strong><strong>$${{netProfit.toFixed(2)}} (¥${{(netProfit*fx).toFixed(2)}})</strong></div>
      `;

      lastReportMd = `# 独立站单品真实毛利与拒付风险诊断书\\n\\n` +
        `- 客单价 AOV: $${{aov.toFixed(2)}}\\n` +
        `- 采购与物流: $${{cogs.toFixed(2)}}\\n` +
        `- 平台+支付抽佣: $${{(feePlatform+feeGateway).toFixed(2)}}\\n` +
        `- 退货+拒付均摊+税备: $${{(feeRefund+feeChargeback+feeTax).toFixed(2)}}\\n` +
        `- 广告 CPA: $${{cpa.toFixed(2)}}\\n` +
        `- **真实单单净利: $${{netProfit.toFixed(2)}} (¥${{(netProfit*fx).toFixed(2)}}) / 净利率 ${{netMarginPct.toFixed(1)}}%**\\n` +
        `- **盈亏平衡 ROAS 生死线: ${{breakEvenRoas.toFixed(2)}}**\\n`;
    }}

    function downloadReport() {{
      const blob = new Blob([lastReportMd], {{ type: 'text/markdown;charset=utf-8' }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'independent-store-margin-report.md';
      a.click();
      URL.revokeObjectURL(url);
    }}

    function openQrModal(title) {{
      if (title) document.getElementById('qrModalTitle').textContent = title;
      document.getElementById('qrModal').classList.add('open');
    }}

    function closeQrModal() {{
      document.getElementById('qrModal').classList.remove('open');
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

    function copyWechat() {{
      const txt = document.getElementById('wxIdText').textContent;
      copyTextWithFallback(txt, '已复制微信号：' + txt);
    }}

    inputs.forEach(id => document.getElementById(id).addEventListener('input', calc));
    inputs.forEach(id => document.getElementById(id).addEventListener('change', calc));
    calc();
  </script>
</body>
</html>
"""
    out_path = dist_dir / "calculator.html"
    out_path.write_text(html_doc, encoding="utf-8")
    return out_path
