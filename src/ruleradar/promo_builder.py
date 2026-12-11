"""Owner-only Xianyu & Xiaohongshu cover card + copywriting studio for instant cash launch."""

from __future__ import annotations

import html
from pathlib import Path

from ruleradar.models import AnalyzedItem


def build_promo_studio(items: list[AnalyzedItem], config: dict, dist_dir: Path) -> Path:
    """Generate dist/promo-cards.html (internal owner tool; not linked in public navbar)."""
    dist_dir.mkdir(parents=True, exist_ok=True)
    top_alerts = [i for i in items if i.analysis.severity in ("critical", "warning")][:3]
    if len(top_alerts) < 3:
        top_alerts = items[:3]

    alert_bullets_html = "".join(
        f"<li><span class='tag'>{html.escape(it.platform)}</span> {html.escape(it.analysis.title_zh)}</li>"
        for it in top_alerts
    )
    alert_bullets_text = "\\n".join(
        f"{idx}. [{it.platform}] {it.analysis.title_zh}（节点：{it.analysis.deadline}）"
        for idx, it in enumerate(top_alerts, 1)
    )

    brand_name = html.escape(str(config.get("brand_name", "RuleRadar 出海合规哨兵")))

    xhs_rule_copy = (
        "独立站卖家和建站团队今晚必看！刚刚自动化巡检完 9 个跨境官方一手英文源，这 3 条变动最容易让人半夜掉单：\n\n"
        + alert_bullets_text
        + "\n\n我用自动化工具把 Shopify / Stripe / PayPal / WooCommerce / Amazon SP-API 做成了每日 17:30 中文合规告警清单（带官方原文 + 三步排查清单，不碰任何店铺账密）。\n\n"
        "需要今日完整清单 + 3天群内免费试听的老板，评论区扣「避坑」或私信我！"
    )

    xhs_calc_copy = (
        "做独立站别再只看广告 ROAS 了！算完这个账很多卖家一身冷汗：\n"
        "Shopify 第三方网关抽佣 + Stripe/PayPal 跨境提现与换汇损耗 + 4% 退货 + 0.6% 拒付（每笔 $15 罚金），隐形抽水直接吃掉 12%-16% 客单价！\n\n"
        "我顺手搓了一个在线【独立站真实毛利 & 拒付生死线计算器】，填 5 个数字直接算出你单品的保本 ROAS 红线，还能一键导出诊断书。\n"
        "评论区扣「计算器」直接发你用，顺带送一份本周 9 大跨境平台官方高危变动清单！"
    )

    xianyu_19_copy = (
        "【拍前先看】跨境独立站官方规则变动每日监控预警（30天体验卡）\n\n"
        "✅ 监控范围（9大官方一手英文源）：Shopify 开发者/商家日志、Stripe、PayPal 故障与API状态、WooCommerce、WordPress、Amazon SP-API、Cloudflare\n"
        "✅ 每日北京时间 17:30 准时推送到您的【飞书 / 企业微信群】或发送日报\n"
        "✅ 含：红黄蓝风险分级 + 受影响角色 + 截止日期 + 3步排查动作 + 官方原文直链\n"
        "✅ 合规声明：100% 仅监控官方公开文档，无需店铺任何账号密码或 API 权限！\n\n"
        "拍下后私聊发我您的飞书/企微群机器人 Webhook（不懂怎么建群机器人我 1 分钟教您），当天下午 17:30 生效！首月体验仅 ¥19.9，觉得省时间再按年续费。"
    )

    xianyu_299_copy = (
        "【24小时极速交付】跨境电商 / 外贸 / 办公 Python 自动化脚本 & 网页小工具定制\n\n"
        "承接范围（高性价比个人开发者直出）：\n"
        "1. 竞品独立站上新 / 价格变动 / 评论抓取监控 + 自动推送飞书/企微\n"
        "2. 跨境平台对账表格自动清洗、SKU 毛利核算 Web 计算器、汇率/物流看板\n"
        "3. 定制网页数据采集、PDF/发票批量解析、企业微信/飞书机器人自动告警\n"
        "4. 附带：高质感英文产品宣传短视频 / 配音 Demo 生成\n\n"
        "拍前请先私聊发需求描述，先出原型演示录屏确认可用再确认收货，小单 ¥299 起，通常 24 小时内交付完整源码与使用说明！"
    )

    cards_data = [
        (
            "卡片 1 · 小红书高危规则引流封面（3:4 截图即用）",
            "bg-red",
            "12月跨境独立站必查红线",
            "这 3 条官方暗改别等封号/对账炸了才看",
            f"<ul>{alert_bullets_html}</ul><div class='pill-cta'>评论区扣【避坑】领完整三步排查清单</div>",
            xhs_rule_copy,
            "copy_1",
        ),
        (
            "卡片 2 · 小红书免费算账工具引流封面",
            "bg-blue",
            "ROAS 2.5 还在亏钱？",
            "独立站隐形抽佣 & 拒付生死线计算器",
            "<ul><li>Shopify 抽佣 + PayPal/Stripe 隐形汇率差</li><li>0.75% 拒付冻结红线预警 + $15/笔罚金</li><li>一键算出保本 ROAS 生死线</li></ul><div class='pill-cta'>评论扣【计算器】免费领在线工具</div>",
            xhs_calc_copy,
            "copy_2",
        ),
        (
            "卡片 3 · 闲鱼 ¥19.9 破冰体验主图",
            "bg-emerald",
            "¥19.9 雇个合规哨兵",
            "Shopify/Stripe/PayPal 规则变动每日推群",
            "<ul><li>9 大跨境官方源 24h 自动巡检</li><li>17:30 准时推飞书/企微群，无需店铺账密</li><li>带截止日期 + 中文三步验证清单</li></ul><div class='pill-cta'>当天开通 · 先试后买零风险</div>",
            xianyu_19_copy,
            "copy_3",
        ),
        (
            "卡片 4 · 闲鱼 ¥299 极速定制主图（榨干 Ultra 20x）",
            "bg-purple",
            "24h 极速交付 · ¥299 起",
            "跨境 Python 脚本 / 网页工具 / 自动监控定制",
            "<ul><li>竞品价格监控 & 飞书/企微告警机器人</li><li>独立站毛利计算器 / 财务表格自动对账</li><li>先看演示录屏再收货 · 交付完整源码</li></ul><div class='pill-cta'>私聊发需求 · 10分钟出评估方案</div>",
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
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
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
  <title>老板专用 · 闲鱼/小红书接单封面与文案工作台 — {brand_name}</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Segoe UI", sans-serif;
      background: #0b1020;
      color: #eef2ff;
      padding: 28px 20px 60px;
      line-height: 1.55;
    }}
    .container {{ max-width: 1080px; margin: 0 auto; }}
    .head {{
      background: #141c38;
      border: 1px solid #2b3b6e;
      border-radius: 16px;
      padding: 20px 24px;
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
      grid-template-columns: 380px 1fr;
      gap: 24px;
      background: #121931;
      border: 1px solid #27345e;
      border-radius: 18px;
      padding: 22px;
      margin-bottom: 24px;
      align-items: start;
    }}
    @media (max-width: 860px) {{
      .studio-row {{ grid-template-columns: 1fr; }}
    }}
    .row-label {{ font-size: 12px; color: #9ec0ff; margin-bottom: 8px; font-weight: 600; }}
    .cover-card {{
      width: 360px;
      height: 480px;
      border-radius: 18px;
      padding: 26px 22px;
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
    .cover-card h2 {{ font-size: 27px; line-height: 1.28; font-weight: 800; margin: 10px 0; }}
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
    .cover-foot {{ font-size: 12px; opacity: 0.75; text-align: right; }}
    .copy-wrap {{ display: flex; flex-direction: column; height: 100%; }}
    textarea {{
      width: 100%;
      min-height: 440px;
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
        <h1>老板专用 · 闲鱼 / 小红书极速出单工作台</h1>
        <p>提示：左侧为标准 360×480 (3:4) 高清封面，用 Mac 快捷键 <code>Cmd + Shift + 4</code> 框选截图即可直接发帖/上架；右侧一键复制文案。</p>
      </div>
      <div style="display:flex;gap:8px;">
        <a class="back-btn" href="./index.html">查看看板</a>
        <a class="back-btn" href="./calculator.html">查看计算器</a>
      </div>
    </header>
    {"".join(blocks)}
  </div>
  <script>
    function copyText(id) {{
      const el = document.getElementById(id);
      el.select();
      navigator.clipboard?.writeText(el.value).then(() => alert('已复制发布文案，可直接粘贴到小红书/闲鱼！'));
    }}
  </script>
</body>
</html>
"""
    out_path = dist_dir / "promo-cards.html"
    out_path.write_text(doc, encoding="utf-8")
    return out_path
