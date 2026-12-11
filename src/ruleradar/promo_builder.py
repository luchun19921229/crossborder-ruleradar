"""Owner-only Xianyu & Xiaohongshu cover card + copywriting studio for instant cash launch."""

from __future__ import annotations

from datetime import datetime, timezone
import html
from pathlib import Path

from ruleradar.models import AnalyzedItem


def build_promo_studio(items: list[AnalyzedItem], config: dict, owner_dir: Path) -> Path:
    """Generate owner/promo-cards.html (strictly outside public dist/ deployment)."""
    owner_dir.mkdir(parents=True, exist_ok=True)
    top_alerts = [i for i in items if i.analysis.severity in ("critical", "warning")][:3]
    if len(top_alerts) < 3:
        top_alerts = items[:3]

    current_month = datetime.now(timezone.utc).astimezone().month
    alert_bullets_html = "".join(
        f"<li><span class='tag'>{html.escape(it.platform)}</span> {html.escape(it.analysis.title_zh)}</li>"
        for it in top_alerts
    )
    alert_bullets_text = "\n".join(
        f"{idx}. [{it.platform}] {it.analysis.title_zh}（节点：{it.analysis.deadline}）"
        for idx, it in enumerate(top_alerts, 1)
    )

    brand_name = html.escape(str(config.get("brand_name", "RuleRadar 出海合规哨兵")))

    xhs_rule_copy = (
        "做独立站尤其是高客单或定制站的老板，这几天先别急着骂财务或找 ERP 背锅！\n"
        "刚刚巡检完 9 个跨境官方一手英文更新日志，这 3 条变动最容易让人半夜掉单/对账卡死：\n\n"
        + alert_bullets_text
        + "\n\n我用自动化工具每天 17:30 把 Shopify / Stripe / PayPal / WooCommerce / Amazon SP-API 的官方英文变动翻成中文三步排查清单（不碰任何店铺账密）。\n\n"
        "需要今日完整原文对照 + 三步自查表的小伙伴，评论区留个【排雷】或【对账】！"
    )

    xhs_calc_copy = (
        "做独立站别再只看广告 ROAS 了！算完这个账很多卖家一身冷汗：\n"
        "Shopify 第三方网关抽佣 + Stripe/PayPal 跨境提现与换汇损耗 + 4% 退货 + 0.6% 拒付（每笔 $15 罚金），隐形抽水直接吃掉 12%-16% 客单价！\n\n"
        "我顺手做了一个【独立站真实毛利 & 拒付生死线计算器】，填 5 个数字直接算出你单品的保本 ROAS 生死线，还能一键导出诊断书。\n"
        "评论区留【计算器】分享给你自测，顺带附一份本周 9 大跨境平台官方高危变动清单！"
    )

    xianyu_19_copy = (
        "【拍前先看】跨境独立站 9 大官方规则变动每日群推送（30天体验 · 包3分钟代配）\n\n"
        "✅ 监控范围：Shopify 开发者/商家日志、Stripe、PayPal 故障与API状态、WooCommerce、WordPress、Amazon SP-API、Cloudflare\n"
        "✅ 每日北京时间 17:30 准时推送到您的【飞书 / 企业微信群】\n"
        "✅ 每条含：红黄蓝风险分级 + 受影响角色 + 截止日期 + 三步排查动作 + 官方原文直链\n"
        "✅ 零权限安全承诺：100% 仅抓官方公开文档，无需任何店铺账号密码或后台授权！\n"
        "✅ 风险逆转保障：拍下后当天远程帮您建好/接通群机器人（3分钟搞定）；7天内未收到真实官方更新全额退款！\n\n"
        "首月体验仅 ¥19.9，拍下后发我群接收地址即可当天 17:30 生效。"
    )

    xianyu_299_copy = (
        "【一口价 24h 极速交付】跨境电商 / 外贸 Python 自动化脚本 & 网页计算器定制\n\n"
        "明码标价拒绝加价，先跑通并看演示录屏确认可用再确认收货：\n"
        "• ¥299 一口价：单源监控脚本（竞品独立站上新/价格变动抓取 + 飞书/企微群自动告警）\n"
        "• ¥599 一口价：多平台财务对账表自动清洗、定制独立站 SKU 毛利/汇率 Web 计算器\n"
        "• 交付内容：完整源码 + 一键运行脚本 + 图文/视频使用说明\n\n"
        "拍前请先私聊发您的具体需求或脱敏表格字段，10 分钟内给您评估可行性与交付时间！"
    )

    cards_data = [
        (
            "卡片 1 · 小红书高危规则引流封面（3:4 截图即用）",
            "bg-red",
            f"{current_month}月跨境独立站必查红线",
            "这 3 条官方暗改别等封号/对账炸了才看",
            f"<ul>{alert_bullets_html}</ul><div class='pill-cta'>评论区留【排雷】领三步自查清单</div>",
            xhs_rule_copy,
            "copy_1",
        ),
        (
            "卡片 2 · 小红书免费算账工具引流封面",
            "bg-blue",
            "ROAS 2.5 还在亏钱？",
            "独立站隐形抽佣 & 拒付生死线计算器",
            "<ul><li>Shopify 抽佣 + PayPal/Stripe 隐形汇率差</li><li>0.75% 拒付冻结红线预警 + $15/笔罚金</li><li>一键算出保本 ROAS 生死线</li></ul><div class='pill-cta'>评论留【计算器】免费领在线工具</div>",
            xhs_calc_copy,
            "copy_2",
        ),
        (
            "卡片 3 · 闲鱼 ¥19.9 破冰体验主图",
            "bg-emerald",
            "¥19.9 雇个合规哨兵",
            "9大跨境平台官方变动每日推群",
            "<ul><li>17:30 准时推飞书/企微群，无需店铺账密</li><li>免费远程3分钟代配机器人</li><li>7天未收到真实更新全额退款</li></ul><div class='pill-cta'>当天开通 · 零权限风险保障</div>",
            xianyu_19_copy,
            "copy_3",
        ),
        (
            "卡片 4 · 闲鱼 ¥299/¥599 一口价定制主图",
            "bg-purple",
            "一口价 · 24h 极速交付",
            "跨境 Python 监控脚本 / 对账网页工具",
            "<ul><li>¥299 单源竞品监控 & 群告警机器人</li><li>¥599 独立站毛利计算器 / 自动对账脚本</li><li>先看演示录屏再收货 · 交付完整源码</li></ul><div class='pill-cta'>私聊发需求 · 10分钟出方案</div>",
            xianyu_299_copy,
            "copy_4",
        ),
    ]

    blocks = []
    for title, bg_cls, badge, headline, body_html, copy_txt, ta_id in cards_data:
        blocks.append(
            f"""
      <section class="studio-row">
        <div class="cover-wrap">
          <div class="row-label">{html.escape(title)}</div>
          <div class="cover-card {bg_cls}">
            <div class="cover-badge">{html.escape(badge)}</div>
            <h2>{html.escape(headline)}</h2>
            <div class="cover-body">{body_html}</div>
            <div class="cover-foot">{brand_name}</div>
          </div>
        </div>
        <div class="copy-wrap">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;gap:8px;flex-wrap:wrap;">
            <strong>配套发布文案（直接复制发闲鱼 / 小红书）</strong>
            <button class="btn-copy" onclick="copyText('{ta_id}')">一键复制文案</button>
          </div>
          <textarea id="{ta_id}" readonly>{html.escape(copy_txt)}</textarea>
        </div>
      </section>
            """
        )

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>老板专用工作台（本地离线 · 勿部署公网）— {brand_name}</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ max-width: 100%; overflow-x: hidden; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Segoe UI", sans-serif;
      background: #0b1020;
      color: #eef2ff;
      padding: 20px 14px 60px;
      line-height: 1.55;
    }}
    .container {{ max-width: 1080px; margin: 0 auto; width: 100%; }}
    .head {{
      background: #141c38;
      border: 1px solid #2b3b6e;
      border-radius: 16px;
      padding: 20px 22px;
      margin-bottom: 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }}
    .head p {{ color: #98a6cc; font-size: 14px; margin-top: 4px; }}
    .studio-row {{
      display: grid;
      grid-template-columns: minmax(0, 360px) minmax(0, 1fr);
      gap: 24px;
      background: #121931;
      border: 1px solid #27345e;
      border-radius: 18px;
      padding: 20px;
      margin-bottom: 24px;
      align-items: start;
    }}
    @media (max-width: 860px) {{
      .studio-row {{ grid-template-columns: minmax(0, 1fr); padding: 14px; }}
    }}
    .row-label {{ font-size: 12px; color: #9ec0ff; margin-bottom: 8px; font-weight: 600; }}
    .cover-card {{
      width: 100%;
      max-width: 360px;
      min-height: 460px;
      border-radius: 18px;
      padding: 24px 20px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      color: #fff;
      box-shadow: 0 18px 40px rgba(0,0,0,0.45);
      border: 1px solid rgba(255,255,255,0.18);
    }}
    .bg-red {{ background: linear-gradient(155deg, #7f1d1d 0%, #1e1b4b 65%, #0f172a 100%); }}
    .bg-blue {{ background: linear-gradient(155deg, #1d4ed8 0%, #0f172a 70%, #090d1c 100%); }}
    .bg-emerald {{ background: linear-gradient(155deg, #047857 0%, #0f172a 70%, #090d1c 100%); }}
    .bg-purple {{ background: linear-gradient(155deg, #6d28d9 0%, #1e1b4b 70%, #090d1c 100%); }}
    .cover-badge {{
      display: inline-block;
      width: fit-content;
      background: rgba(255,255,255,0.18);
      padding: 5px 12px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: 700;
    }}
    .cover-card h2 {{ font-size: 25px; line-height: 1.28; font-weight: 800; margin: 10px 0; }}
    .cover-body ul {{
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 10px;
      font-size: 14px;
      background: rgba(0,0,0,0.28);
      padding: 14px;
      border-radius: 12px;
      border: 1px solid rgba(255,255,255,0.12);
    }}
    .tag {{
      background: rgba(255,255,255,0.2);
      padding: 1px 6px;
      border-radius: 5px;
      font-size: 11px;
      font-weight: 700;
      margin-right: 4px;
    }}
    .pill-cta {{
      margin-top: 14px;
      background: #facc15;
      color: #111827;
      font-weight: 800;
      text-align: center;
      padding: 9px 12px;
      border-radius: 10px;
      font-size: 14px;
    }}
    .cover-foot {{ font-size: 12px; opacity: 0.75; text-align: right; margin-top: 10px; }}
    .copy-wrap {{ display: flex; flex-direction: column; height: 100%; width: 100%; }}
    textarea {{
      width: 100%;
      max-width: 100%;
      min-height: 400px;
      background: #0b1020;
      border: 1px solid #27345e;
      border-radius: 12px;
      color: #dbe3ff;
      padding: 14px;
      font-size: 14px;
      line-height: 1.6;
      resize: vertical;
    }}
    .btn-copy {{
      cursor: pointer;
      background: #4b7bec;
      border: none;
      color: #fff;
      padding: 8px 14px;
      border-radius: 8px;
      font-size: 13px;
      font-weight: 600;
    }}
    .btn-copy:hover {{ background: #3867d6; }}
    a.back-btn {{
      background: #192242;
      border: 1px solid #354780;
      color: #fff;
      padding: 9px 14px;
      border-radius: 10px;
      text-decoration: none;
      font-size: 13px;
      font-weight: 600;
    }}
  </style>
</head>
<body>
  <div class="container">
    <header class="head">
      <div>
        <h1>老板专用 · 闲鱼 / 小红书极速出单工作台（仅本地使用）</h1>
        <p>提示：左侧为 3:4 封面，用 <code>Cmd + Shift + 4</code> 框选截图即可；右侧点「一键复制文案」（兼容 file:// 离线打开）。</p>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <a class="back-btn" href="../dist/index.html">查看看板</a>
        <a class="back-btn" href="../dist/calculator.html">查看计算器</a>
      </div>
    </header>
    {"".join(blocks)}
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
      window.prompt('当前环境受限，请全选并按 Cmd+C / 长按复制：', text);
    }}
    function copyText(id) {{
      const el = document.getElementById(id);
      copyTextWithFallback(el.value, '已复制发布文案，可直接粘贴到小红书/闲鱼！');
    }}
    (function applyCardCaptureMode() {{
      const params = new URLSearchParams(window.location.search);
      const cardNum = parseInt(params.get('card') || '', 10);
      if (!cardNum || cardNum < 1) return;
      const cards = document.querySelectorAll('.cover-card');
      const target = cards[cardNum - 1];
      if (!target) return;
      document.body.style.padding = '0';
      document.body.style.margin = '0';
      document.body.innerHTML = '';
      target.style.width = '360px';
      target.style.maxWidth = '360px';
      target.style.height = '480px';
      target.style.minHeight = '480px';
      target.style.borderRadius = '0';
      target.style.boxShadow = 'none';
      document.body.appendChild(target);
    }})();
  </script>
</body>
</html>
"""
    out_path = owner_dir / "promo-cards.html"
    out_path.write_text(doc, encoding="utf-8")
    return out_path
