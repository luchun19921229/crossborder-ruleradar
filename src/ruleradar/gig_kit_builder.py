"""Owner-only 10-Day $200 (¥1,450) War Console & Cash Kit (synced to data/clients.json & config.json)."""

from __future__ import annotations

import html
from pathlib import Path

from ruleradar.html_common import CLIPBOARD_JS, COMMON_CSS, get_sku


def build_gig_kit(
    config: dict,
    owner_dir: Path,
    revenue_summary: dict | None = None,
) -> Path:
    """Generate owner/gig-factory-kit.html strictly outside public dist/ deployment."""
    owner_dir.mkdir(parents=True, exist_ok=True)
    brand_name = html.escape(str(config.get("brand_name", "RuleRadar 出海合规哨兵")))

    sku_family = get_sku(config, "family_split", "¥45/月（季付 ¥120）")
    sku_visual = get_sku(config, "visual_pack", "¥99/套")
    sku_report = get_sku(config, "report_199", "¥199/份")
    sku_299 = get_sku(config, "custom_299", "¥299 一口价")
    sku_599 = get_sku(config, "custom_599", "¥599 一口价")
    p_agency = str((config.get("pricing_agency") or {}).get("price", "¥1,299/年"))

    rev = revenue_summary or {}
    billing_month = html.escape(str(rev.get("billing_month", "当月")))
    monthly_cost = float(rev.get("monthly_cost_cny", 1450.0))
    total_paid = float(rev.get("total_paid_cny", 0.0))
    remaining = float(rev.get("remaining_to_break_even_cny", max(0.0, monthly_cost - total_paid)))
    recovery_pct = min(100.0, max(0.0, float(rev.get("recovery_pct", 0.0))))
    total_orders = int(rev.get("total_orders", 0))
    expiring_names = [html.escape(str(n)) for n in (rev.get("expiring_within_3d") or [])]

    status_line = (
        f"🎉 本月 ({billing_month}) 已实收 ¥{total_paid:.2f}（{total_orders} 单）· 已 100% 回本！"
        if remaining <= 0 and total_paid > 0
        else f"本月 ({billing_month}) 真实账本实收：¥{total_paid:.2f} ({recovery_pct:.1f}% · {total_orders} 单) · 距 ¥{monthly_cost:.0f} 还差 ¥{remaining:.2f}"
    )

    expiring_badge = (
        f"<div style='margin-top:8px;color:#ffb84d;font-size:13px;'>⚠️ 3日内到期续费：{', '.join(expiring_names)}</div>"
        if expiring_names
        else ""
    )

    scripts_data = [
        (
            f"1. 今晚立刻发 · 熟人家庭组拼车话术（4席 × {sku_family['price']}）",
            "仅限现实中认识的同事/亲友微信小群！严禁公开在闲鱼/贴吧招陌生人（防连坐封号）。",
            f"手头开了个顶配 Google AI Ultra 家庭组，自带 YouTube Premium 无广告（含 YT Music）和人均大空间 Google One 云盘，多出 4 个熟人车位，只拉认识的朋友分摊，{sku_family['price']}，要的直接微信转我发邮箱拉你进组。",
            "sc_family",
        ),
        (
            "2. 闲鱼白天防失联 · 自动回复筛选话术（解决上班无法秒回）",
            "挂在闲鱼自动回复里，白天不看手机也能自动过滤白嫖党、让高意向买家把素材直接发来。",
            "老板好，白天工作时间回复稍慢，晚上 20:30 统一出样片/Demo！一口价不扯皮，先出 720P 水印样图或 30 秒运行录屏确认满意再发原件。请直接把以下 3 项发我，我午休看到直接排单：\n① 您的原图 / 脱敏 CSV 样本列头 / 目标公开链接；\n② 用途（亚马逊主图 / TikTok 竖屏 / 自动对账 / 群告警）；\n③ 想要的风格或输出格式。\n注：不接明星人脸、知名 IP、需要登录/突破反爬的违规需求。",
            "sc_xianyu_auto",
        ),
        (
            f"3. 卖家群 / 外包需求 · 10分钟先出Demo杀手锏话术（{sku_299['price']} / {sku_599['price']}）",
            "在跨境微信群、闲鱼或筛选后的真实外包帖看到『对账/表格/监控/计算器』需求时使用：",
            f"看完你的需求，核心卡点其实在字段映射/自动校验。我这边手里有跑通的同类本地脚本模板，把你的字段替换进去 10 分钟就能出可执行原型。你方便发 10 行脱敏样本（或表头列名）吗？我今晚先跑通给你录个 30 秒运行演示视频验货，逻辑对了再按 {sku_299['price']} 或 {sku_599['price']} 拍定金开工。",
            "sc_v2ex_demo",
        ),
        (
            f"4. 闲鱼视觉爆款商品文案（{sku_visual['price']} 跨境短视频或 3 张 4K 抠图/场景套）",
            "用 Ultra 自带的 Google Flow + Nano Banana 3 + Gemini TTS 产能，成本 ¥0，12分钟出单。",
            f"【一口价 {sku_visual['price']} · 24h 出片】{sku_visual['desc']}\n\n✅ 先发产品实拍或白底图，先出 720P 带水印预览图/样片确认主体不变形再发无水印 4K/高清原件！\n✅ 适合独立站首屏动效、TikTok 带货测试、亚马逊换场景精修。\n⚠️ 不接真实明星人脸、知名影视动漫 IP 及复杂包装小字直出。",
            "sc_visual_sku",
        ),
        (
            "5. 小红书合规「价值交付型评论」截流话术（零违禁词防封号）",
            "搜『求白底图』『求对账』『求产品视频』筛选【最新发布】，在24小时内帖子下留这条：",
            "如果是多平台账单对不上/白底图有毛边，其实不用自己手动一行行核对或 PS 抠。我刚好给类似店铺写过自动对账对比脚本（或测过无损透明抠图对比），顺手录了个 30 秒实操效果，有需要参考的话可以踢我发你看看思路～",
            "sc_xhs_comment",
        ),
        (
            "6. 防白嫖三步锁死收款话术（发代码/原图前必用）",
            "永远先发带水印图或 30 秒运行录屏，等对方回复「确认可用」+ 拍下/转账后再发原文件。",
            "老板，您的【对账差异表/监控Demo/4K样片】已经跑通了！这是刚录的 30 秒实机运行录屏（或 720P 带水印预览图），您确认下字段和效果是否符合预期。确认没问题的话，走平台拍单（或微信直转）后我立刻把完整源码/无水印原文件和使用说明打包发您。源码交付后因第三方网站改版造成的改动不在免费售后范围内哦。",
            "sc_lock_pay",
        ),
    ]

    prompts_data = [
        (
            "Prompt A · Google Flow / Omni 1.2 Flash 英文商拍短视频模板（SKU · ¥99/套）",
            "先用 Nano Banana 3 出首帧图，再喂给 Flow 跑 5s 运镜，最后配 Gemini TTS 英文口播。",
            """Commercial Product Film | Ultra-Photorealistic | Tactile Materiality | No CGI Plastic Look.

Subject: {PRODUCT_NAME}, crafted from {MATERIAL_AND_FINISH}, resting on {SURFACE, e.g., natural travertine stone slab with subtle surface pores}. Subtle authentic imperfections: microscopic machining grain and fine floating dust particles in the sunlight.
Environment in motion: Sunlit minimalist studio by a window, sheer linen curtain swaying gently in a soft breeze, dappled shadows drifting across the wall.
Camera & Lighting: Sony VENICE cinema camera, Canon K-35 50mm lens at f/2.0, creamy bokeh, warm 45-degree side key light, crisp edge rim light.
Camera Movement: Single continuous shot, low 15-degree hero angle, slow steady push-in toward the focal texture, subtle handheld breathing micro-float.
Audio: Natural quiet room tone, crisp tactile click at 2.5s, soft airy ambient breeze, no clutter music.""",
            "pr_flow",
        ),
        (
            "Prompt B · Nano Banana 3 首帧锁定 / 4K 商拍场景图模板（SKU · ¥99/套）",
            "搭配 Nano Banana 3（透明抠图用 background='transparent'，场景图用 4K）。",
            """Commercial still-life product photography of {PRODUCT_NAME} made of {MATERIAL_DETAILS}, positioned at a three-quarter hero angle on {SURFACE_WITH_IMPERFECTIONS, e.g., weathered oak wood with subtle grain}. Environment: sunlit Nordic living space with soft out-of-focus sheer curtains. Lighting: directional golden-hour natural side light from left, silver reflector fill on right, clean specular rim light. Camera: medium format digital camera, 85mm macro lens at f/4, crisp detail, realistic micro-dust, zero artificial 3D polish, 4K editorial quality.""",
            "pr_banana",
        ),
        (
            f"Prompt C · Antigravity 15分钟客户代码定制万能提示词（{sku_299['price']} / {sku_599['price']}）",
            "接到需求后，把这段 + 客户脱敏样本发给 Antigravity，10分钟出可执行 Demo：",
            """帮我基于项目目录 gig_templates/ 里的现成母版（price_monitor_starter.py 或 excel_reconcile_starter.py），在 workspace 下为客户极速定制一个可交付的小脚本：
1. 客户输入：{粘贴客户发来的脱敏CSV表头或目标公开网址}
2. 期望输出：{粘贴客户要的表格/飞书群告警/Markdown汇总格式}
3. 要求：零多余依赖、附带 1 份模拟样本数据的 pytest 验证测试、生成一份 1 页极简中文 README 运行说明，跑通命令让我直接录 30 秒演示视频给客户验货。""",
            "pr_code",
        ),
    ]

    schedule_rows = [
        ("Day 1–2", "熟人暖池 + 闲鱼上架", f"熟人家庭组 4 席分摊（{sku_family['price']}）；闲鱼上架视觉单（{sku_visual['price']}）与脚本定制（{sku_299['price']} / {sku_599['price']}）", "目标 ≥ ¥360"),
        ("Day 3–4", "视觉出单 + 首单监控脚本", f"用 Flow/Nano Banana 3 接视觉单（{sku_visual['price']}）；改写 price_monitor_starter.py 录屏成交首单（{sku_299['price']}）", "累计 ≥ ¥758"),
        ("Day 5–7", "高客单对账脚本 + 研报", f"改写 excel_reconcile_starter.py 成交对账单（{sku_599['price']}）或深度研报（{sku_report['price']}）", "冲破 ¥1,450 回本线"),
        ("Day 8–10", "服务商白标切入 + 月度复购", f"向代运营/ERP 客户切入 RuleRadar 白标版（{p_agency}）或老客二次加单", "实收 ≥ ¥1,450"),
    ]

    script_cards = [
        f"""
      <div class="card">
        <div class="card-head">
          <div>
            <h3>{html.escape(title)}</h3>
            <p class="tip">{html.escape(tip)}</p>
          </div>
          <button class="btn" onclick="copyById('{tid}')">一键复制</button>
        </div>
        <textarea id="{tid}" readonly>{html.escape(content)}</textarea>
      </div>"""
        for title, tip, content, tid in scripts_data
    ]

    prompt_cards = [
        f"""
      <div class="card">
        <div class="card-head">
          <div>
            <h3>{html.escape(title)}</h3>
            <p class="tip">{html.escape(tip)}</p>
          </div>
          <button class="btn" onclick="copyById('{pid}')">一键复制 Prompt</button>
        </div>
        <textarea id="{pid}" readonly>{html.escape(content)}</textarea>
      </div>"""
        for title, tip, content, pid in prompts_data
    ]

    sched_html = "".join(
        f"<tr><td><strong>{html.escape(d)}</strong></td><td>{html.escape(w)}</td><td>{html.escape(a)}</td><td style='color:#4dd4ac;font-weight:700;'>{html.escape(t)}</td></tr>"
        for d, w, a, t in schedule_rows
    )

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>老板专用 · 10天回血 $200 (¥1,450) 战时控制台 — {brand_name}</title>
  <style>
    {COMMON_CSS}
    body {{ padding: 22px 16px 60px; }}
    .container {{ max-width: 1120px; margin: 0 auto; }}
    .hero {{
      background: linear-gradient(135deg, rgba(91,140,255,0.2), rgba(77,212,172,0.1));
      border: 1px solid #2b3b6e;
      border-radius: 18px;
      padding: 22px 24px;
      margin-bottom: 22px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 14px;
    }}
    .hero p {{ color: #98a6cc; font-size: 14px; margin-top: 4px; }}
    .tracker {{
      background: #121931;
      border: 1px solid #27345e;
      border-radius: 16px;
      padding: 20px;
      margin-bottom: 24px;
    }}
    .progress-outer {{
      height: 18px;
      background: #0b1020;
      border-radius: 999px;
      border: 1px solid #27345e;
      overflow: hidden;
      margin: 12px 0;
    }}
    .progress-inner {{
      height: 100%;
      width: {recovery_pct:.1f}%;
      background: linear-gradient(90deg, #4b7bec, #4dd4ac);
    }}
    .cmd-gen {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 12px;
      align-items: center;
    }}
    .cmd-gen input, .cmd-gen select {{
      background: #0b1020;
      border: 1px solid #27345e;
      color: #eef2ff;
      padding: 9px 12px;
      border-radius: 9px;
      font-size: 13px;
    }}
    .cmd-box {{
      margin-top: 10px;
      background: #0b1020;
      border: 1px solid #27345e;
      border-radius: 10px;
      padding: 10px 12px;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 12px;
      color: #4dd4ac;
      word-break: break-all;
    }}
    .btn-ghost {{ background: #192242; border: 1px solid #354780; }}
    .section-title {{ font-size: 19px; margin: 24px 0 12px; }}
    .grid-2 {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
      gap: 16px;
    }}
    .card {{
      background: #121931;
      border: 1px solid #27345e;
      border-radius: 14px;
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }}
    .card-head {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 10px;
    }}
    .card h3 {{ font-size: 15px; }}
    .tip {{ font-size: 12px; color: #98a6cc; margin-top: 2px; }}
    textarea {{
      width: 100%;
      min-height: 150px;
      background: #0b1020;
      border: 1px solid #27345e;
      border-radius: 10px;
      color: #dbe3ff;
      padding: 10px 12px;
      font-size: 13px;
      line-height: 1.55;
      resize: vertical;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      background: #121931;
      border: 1px solid #27345e;
      border-radius: 14px;
      overflow: hidden;
      font-size: 13px;
    }}
    th, td {{
      padding: 10px 12px;
      text-align: left;
      border-bottom: 1px solid #202b4f;
    }}
    th {{ background: #192242; color: #cbd7ff; }}
  </style>
</head>
<body>
  <div class="container">
    <header class="hero">
      <div>
        <h1>老板专用 · 10天回血 $200 (¥1,450) 战时控制台（仅本地离线使用）</h1>
        <p>每日严格 ≤ 45 分钟。全部报价从 <code>config.json</code> 生成，回血进度直接读取真实账本 <code>data/clients.json</code>。</p>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <a class="btn btn-ghost" href="./promo-cards.html">小红书/闲鱼封面台</a>
        <a class="btn btn-ghost" href="../dist/portfolio.html">客户作品集页</a>
        <a class="btn btn-ghost" href="../dist/calculator.html">毛利计算器</a>
      </div>
    </header>

    <section class="tracker">
      <div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:10px;">
        <h2>真实月度现金回血进度条（单一账本：`data/clients.json`）</h2>
        <div id="trackerStats" style="font-size:17px;font-weight:800;color:#4dd4ac;">{html.escape(status_line)}</div>
      </div>
      <div class="progress-outer"><div class="progress-inner"></div></div>
      {expiring_badge}
      <p style="font-size:12px;color:#98a6cc;margin-top:8px;">快速生成真实入账命令（复制回终端执行后即写入 <code>data/clients.json</code> 并自动刷新本页）：</p>
      <div class="cmd-gen">
        <input id="cliName" type="text" placeholder="客户/订单备注（如：家庭组-张三）" style="flex:1;min-width:200px;" />
        <select id="cliPlan">
          <option value="family_split">family_split (家庭组分摊)</option>
          <option value="visual_pack">visual_pack (¥99 视觉套)</option>
          <option value="report_199">report_199 (¥199 研报)</option>
          <option value="custom_299">custom_299 (¥299 监控)</option>
          <option value="custom_599">custom_599 (¥599 对账/工具)</option>
          <option value="trial_19_9">trial_19_9 (¥19.9 体验卡)</option>
          <option value="pro_399">pro_399 (¥399 专业版)</option>
          <option value="agency_1299">agency_1299 (¥1,299 白标版)</option>
        </select>
        <input id="cliPaid" type="number" step="0.1" value="120" placeholder="实收金额(¥)" style="width:120px;" />
        <button class="btn btn-primary" onclick="copyAddClientCmd()">生成并复制入账命令</button>
      </div>
      <div class="cmd-box" id="cliPreview"></div>
    </section>

    <h2 class="section-title">一、10天战时排期表（与 <code>config.json</code> 口径 100% 同步）</h2>
    <table>
      <thead>
        <tr><th>阶段</th><th>主战区</th><th>核心动作</th><th>阶段目标</th></tr>
      </thead>
      <tbody>{sched_html}</tbody>
    </table>

    <h2 class="section-title">二、6 套即刻开枪收钱话术（一键复制）</h2>
    <div class="grid-2">{"".join(script_cards)}</div>

    <h2 class="section-title">三、Ultra 20x 15分钟出活母版 Prompt（Flow / Nano Banana 3 / Antigravity）</h2>
    <div class="grid-2">{"".join(prompt_cards)}</div>
  </div>

  <script>
    {CLIPBOARD_JS}
    function copyById(id) {{
      copyTextWithFallback(document.getElementById(id).value, '已复制内容，可直接粘贴使用！');
    }}
    function buildCliCmd() {{
      const name = (document.getElementById('cliName').value.trim() || '新成交客户').replace(/"/g, '');
      const plan = document.getElementById('cliPlan').value;
      const paid = Math.max(0.1, parseFloat(document.getElementById('cliPaid').value) || 0);
      const cmd = `uv run ruleradar add-client --name "${{name}}" --plan ${{plan}} --paid ${{paid}} --channel none && uv run ruleradar build-site`;
      document.getElementById('cliPreview').textContent = cmd;
      return cmd;
    }}
    function copyAddClientCmd() {{
      const cmd = buildCliCmd();
      copyTextWithFallback(cmd, '已复制真实入账命令，请粘贴到终端执行！');
    }}
    document.getElementById('cliName').addEventListener('input', buildCliCmd);
    document.getElementById('cliPlan').addEventListener('change', buildCliCmd);
    document.getElementById('cliPaid').addEventListener('input', buildCliCmd);
    buildCliCmd();
  </script>
</body>
</html>
"""
    out_path = owner_dir / "gig-factory-kit.html"
    out_path.write_text(doc, encoding="utf-8")
    return out_path
