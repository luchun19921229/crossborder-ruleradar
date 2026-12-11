"""Owner-only 10-Day $200 (¥1,450) War Console & Cash Factory Kit (owner/gig-factory-kit.html)."""

from __future__ import annotations

import html
from pathlib import Path


def build_gig_kit(config: dict, owner_dir: Path) -> Path:
    """Generate owner/gig-factory-kit.html strictly outside public dist/ deployment."""
    owner_dir.mkdir(parents=True, exist_ok=True)
    brand_name = html.escape(str(config.get("brand_name", "RuleRadar 出海合规哨兵")))

    scripts_data = [
        (
            "1. 今晚立刻发 · 熟人家庭组拼车话术（4席 × ¥90 = 立回 ¥360）",
            "仅限现实中认识的同事/亲友微信小群！严禁公开在闲鱼/贴吧招陌生人（防连坐封号）。",
            "手头开了个顶配 Google AI Ultra 家庭组，自带 YouTube Premium 无广告（含 YT Music）和人均大空间 Google One 云盘，多出 4 个熟人车位，只拉认识的朋友分摊，¥90/人（或 ¥45/月），要的直接微信转我发邮箱拉你进组。",
            "sc_family",
        ),
        (
            "2. 闲鱼白天防失联 · 自动回复筛选话术（解决上班无法秒回）",
            "挂在闲鱼自动回复里，白天不看手机也能自动过滤白嫖党、让高意向买家把素材直接发来。",
            "老板好，白天工作时间回复稍慢，晚上 20:30 统一出样片/Demo！一口价不扯皮，先出 720P 水印样图或 30 秒运行录屏确认满意再发原件。请直接把以下 3 项发我，我午休看到直接排单：\n① 您的原图 / 脱敏 CSV 样本列头 / 目标公开链接；\n② 用途（亚马逊主图 / TikTok 竖屏 / 自动对账 / 群告警）；\n③ 想要的风格或输出格式。\n注：不接明星人脸、知名 IP、需要登录/突破反爬的违规需求。",
            "sc_xianyu_auto",
        ),
        (
            "3. V2EX / 电鸭 / 微信群 · 10分钟先出Demo杀手锏话术（客单 ¥299–¥599）",
            "刷 V2EX /go/outsourcing、电鸭、跨境群看到『对账/表格/监控/计算器』需求，直接甩这句：",
            "看完你的需求，核心卡点其实在字段映射/自动校验。我这边手里有跑通的同类本地脚本模板，把你的字段替换进去 10 分钟就能出可执行原型。你方便发 10 行脱敏样本（或表头列名）吗？我今晚先跑通给你录个 30 秒运行演示视频验货，逻辑对了再拍定金开工。",
            "sc_v2ex_demo",
        ),
        (
            "4. 闲鱼视觉爆款商品文案（¥99 跨境短视频 / ¥69 8K透明抠图3张套）",
            "用 Ultra 独占的 Google Flow + Nano Banana 3 + Gemini 3.8 TTS 产能，成本 ¥0，12分钟出单。",
            "【一口价 24h 出片】跨境独立站/TikTok/亚马逊 5s 电影级产品展示视频 + 真人级英文母语配音（¥99） / 原生透明 PNG 抠图+4K真实场景图 3 张套（¥69）\n\n✅ 先发产品实拍或白底图，先出 720P 带水印预览图/样片确认主体不变形再发无水印 4K/高清原件！\n✅ 适合独立站首屏动效、TikTok 带货测试、亚马逊换场景精修。\n⚠️ 不接真实明星人脸、知名影视动漫 IP 及复杂包装小字直出。",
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
            "Prompt A · Google Flow / Omni 1.2 Flash 英文商拍短视频模板（SKU 1 · ¥99）",
            "先用 Nano Banana 3 出首帧图，再喂给 Flow / gemini-omni-1.2-flash 跑 5s 运镜，最后配 Gemini 3.8 TTS 英文口播。",
            """Commercial Product Film | Ultra-Photorealistic | Tactile Materiality | No CGI Plastic Look.

Subject: {PRODUCT_NAME}, crafted from {MATERIAL_AND_FINISH}, resting on {SURFACE, e.g., natural travertine stone slab with subtle surface pores}. Subtle authentic imperfections: microscopic machining grain and fine floating dust particles in the sunlight.
Environment in motion: Sunlit minimalist studio by a window, sheer linen curtain swaying gently in a soft breeze, dappled shadows drifting across the wall.
Camera & Lighting: Sony VENICE cinema camera, Canon K-35 50mm lens at f/2.0, creamy bokeh, warm 45-degree side key light, crisp edge rim light.
Camera Movement: Single continuous shot, low 15-degree hero angle, slow steady push-in toward the focal texture, subtle handheld breathing micro-float.
Audio: Natural quiet room tone, crisp tactile click at 2.5s, soft airy ambient breeze, no clutter music.""",
            "pr_flow",
        ),
        (
            "Prompt B · Nano Banana 3 首帧锁定 / 4K 商拍场景图模板（SKU 2 · ¥69–¥129）",
            "搭配 gemini-nano-banana-3（透明抠图用 background='transparent'，场景图用 4K）。",
            """Commercial still-life product photography of {PRODUCT_NAME} made of {MATERIAL_DETAILS}, positioned at a three-quarter hero angle on {SURFACE_WITH_IMPERFECTIONS, e.g., weathered oak wood with subtle grain}. Environment: sunlit Nordic living space with soft out-of-focus sheer curtains. Lighting: directional golden-hour natural side light from left, silver reflector fill on right, clean specular rim light. Camera: medium format digital camera, 85mm macro lens at f/4, crisp detail, realistic micro-dust, zero artificial 3D polish, 4K editorial quality.""",
            "pr_banana",
        ),
        (
            "Prompt C · Antigravity 15分钟客户代码定制万能提示词（SKU A/B · ¥299–¥599）",
            "接到闲鱼/V2EX/微信群订单后，直接把这段 + 客户脱敏样本发给 Antigravity，10分钟出可执行 Demo：",
            """帮我基于项目目录 gig_templates/ 里的现成母版（price_monitor_starter.py 或 excel_reconcile_starter.py），在 workspace 下为客户极速定制一个可交付的小脚本：
1. 客户输入：{粘贴客户发来的脱敏CSV表头或目标公开网址}
2. 期望输出：{粘贴客户要的表格/飞书群告警/Markdown汇总格式}
3. 要求：零多余依赖、附带 1 份模拟样本数据的 pytest 验证测试、生成一份 1 页极简中文 README 运行说明，跑通命令让我直接录 30 秒演示视频给客户验货。""",
            "pr_code",
        ),
    ]

    schedule_rows = [
        ("Day 1 (12-12)", "熟人暖池 + 闲鱼上架", "午休发家庭组 4 席拼车；晚间上架闲鱼 2 个视觉一口价 + 配自动回复", "≥ ¥360"),
        ("Day 2 (12-13)", "V2EX/电鸭 + 闲鱼视觉首单", "午休扫 V2EX/电鸭新帖丢 Demo 钩子；晚间出 1 单透明图/场景套", "≥ ¥468.8"),
        ("Day 3 (12-14)", "代码母版第 1 单 + 调度点", "Antigravity 15 分钟改写监控母版录屏锁单 ¥299 + SVG 图标包 ¥49", "≥ ¥816.8"),
        ("Day 4 (12-15)", "跨境短视频 SKU 1 冲锋", "Flow + TTS 15 分钟出英文产品视频 ¥99 + 微信群体验卡", "≥ ¥955.6"),
        ("Day 5 (12-16)", "Deep Research 快诊 + 视觉", "Deep Research Max 出 1 份竞品/合规快诊 ¥99 + 商拍 3 张套 ¥69", "≥ ¥1,123.6"),
        ("Day 6 (12-17)", "高客单代码第 2 单建仓 + 调度点", "若未达 ¥650 立刻切高客单急救包；对齐第 2 单对账脚本表头", "≥ ¥1,212.5"),
        ("Day 7 (12-18)", "代码第 2 单交割（冲破回本线！）", "改写 excel_reconcile_starter.py 跑通样本录屏收款 ¥399", "≥ ¥1,611.5"),
        ("Day 8–10", "老客加单 + 零账期微信直转 + 关账", "只接微信直转短平快单，催收闲鱼确认收货，CFO 关账核验可用 RMB", "实收 ≥ ¥1,450"),
    ]

    script_cards = []
    for title, tip, content, tid in scripts_data:
        script_cards.append(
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
      </div>
            """
        )

    prompt_cards = []
    for title, tip, content, pid in prompts_data:
        prompt_cards.append(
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
      </div>
            """
        )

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
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{ max-width: 100%; overflow-x: hidden; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Segoe UI", sans-serif;
      background: #0b1020;
      color: #eef2ff;
      padding: 22px 16px 60px;
      line-height: 1.55;
    }}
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
      width: 0%;
      background: linear-gradient(90deg, #4b7bec, #4dd4ac);
      transition: width 0.25s ease;
    }}
    .ledger-form {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 12px;
    }}
    .ledger-form input {{
      background: #0b1020;
      border: 1px solid #27345e;
      color: #eef2ff;
      padding: 9px 12px;
      border-radius: 9px;
      font-size: 14px;
    }}
    .btn {{
      cursor: pointer;
      background: #4b7bec;
      border: none;
      color: #fff;
      padding: 9px 14px;
      border-radius: 9px;
      font-size: 13px;
      font-weight: 600;
      white-space: nowrap;
    }}
    .btn-ghost {{
      background: #192242;
      border: 1px solid #354780;
    }}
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
    .entry-list {{
      margin-top: 10px;
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      font-size: 12px;
    }}
    .entry-pill {{
      background: #192242;
      border: 1px solid #2d3d70;
      padding: 4px 10px;
      border-radius: 999px;
      display: inline-flex;
      gap: 6px;
      align-items: center;
    }}
  </style>
</head>
<body>
  <div class="container">
    <header class="hero">
      <div>
        <h1>老板专用 · 10天回血 $200 (¥1,450) 战时控制台（仅本地离线使用）</h1>
        <p>每日严格 ≤ 45 分钟（午休 15 分钟抢信号 + 晚间 30 分钟出 Demo 收钱）。全部脚本与提示词支持 file:// 一键复制。</p>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <a class="btn btn-ghost" style="text-decoration:none;" href="./promo-cards.html">小红书/闲鱼封面台</a>
        <a class="btn btn-ghost" style="text-decoration:none;" href="../dist/portfolio.html">客户作品集页</a>
        <a class="btn btn-ghost" style="text-decoration:none;" href="../dist/calculator.html">毛利计算器</a>
      </div>
    </header>

    <section class="tracker">
      <div style="display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:10px;">
        <h2>实时现金回血进度条（目标：¥1,450.00 / 10天）</h2>
        <div id="trackerStats" style="font-size:18px;font-weight:800;color:#4dd4ac;">已回款 ¥0.00 (0.0%) · 还差 ¥1,450.00</div>
      </div>
      <div class="progress-outer"><div class="progress-inner" id="progressBar"></div></div>
      <div class="ledger-form">
        <input id="txName" type="text" placeholder="订单来源（如：家庭组-张三 / 闲鱼-对账脚本）" style="flex:1;min-width:220px;" />
        <input id="txAmt" type="number" step="0.1" placeholder="实收金额 (¥)" style="width:140px;" />
        <button class="btn" onclick="addTx()">记一笔到账</button>
        <button class="btn btn-ghost" onclick="clearTx()">清空本地演示记录</button>
      </div>
      <div class="entry-list" id="txList"></div>
    </section>

    <h2 class="section-title">一、10天战时排期表（Day 1 – Day 10 · 每日 ≤ 45 分钟）</h2>
    <table>
      <thead>
        <tr><th>日期</th><th>今日主战区</th><th>午休15m + 晚间30m关键动作</th><th>累计真实到账目标</th></tr>
      </thead>
      <tbody>{sched_html}</tbody>
    </table>

    <h2 class="section-title">二、6 套即刻开枪收钱话术（一键复制）</h2>
    <div class="grid-2">{"".join(script_cards)}</div>

    <h2 class="section-title">三、Ultra 20x 15分钟出活母版 Prompt（Flow / Nano Banana 3 / Antigravity）</h2>
    <div class="grid-2">{"".join(prompt_cards)}</div>
  </div>

  <script>
    const TARGET = 1450.0;
    const STORAGE_KEY = 'ruleradar_10day_cash_ledger_v1';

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
      window.prompt('当前环境受限，请全选并复制：', text);
    }}
    function copyById(id) {{
      copyTextWithFallback(document.getElementById(id).value, '已复制内容，可直接粘贴使用！');
    }}

    function loadLedger() {{
      try {{
        return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
      }} catch (e) {{
        return [];
      }}
    }}
    function renderLedger() {{
      const rows = loadLedger();
      const total = rows.reduce((s, r) => s + Number(r.amt || 0), 0);
      const pct = Math.min(100, (total / TARGET) * 100);
      const gap = Math.max(0, TARGET - total);
      document.getElementById('progressBar').style.width = pct.toFixed(1) + '%';
      document.getElementById('trackerStats').textContent =
        gap === 0
          ? `🎉 已回本！实收 ¥${{total.toFixed(2)}} (${{(total/TARGET*100).toFixed(1)}}%) · 净赚 ¥${{(total-TARGET).toFixed(2)}}`
          : `已回款 ¥${{total.toFixed(2)}} (${{(total/TARGET*100).toFixed(1)}}%) · 还差 ¥${{gap.toFixed(2)}}`;
      document.getElementById('txList').innerHTML = rows.map((r, idx) =>
        `<span class="entry-pill">${{r.name}}: <strong>¥${{Number(r.amt).toFixed(1)}}</strong> <a href="#" style="color:#ff5d6c;" onclick="delTx(${{idx}});return false;">×</a></span>`
      ).join('');
    }}
    function addTx() {{
      const name = document.getElementById('txName').value.trim();
      const amt = parseFloat(document.getElementById('txAmt').value);
      if (!name || isNaN(amt) || amt <= 0) {{
        alert('请填写订单来源和有效收款金额');
        return;
      }}
      const rows = loadLedger();
      rows.push({{ name, amt }});
      localStorage.setItem(STORAGE_KEY, JSON.stringify(rows));
      document.getElementById('txName').value = '';
      document.getElementById('txAmt').value = '';
      renderLedger();
    }}
    function delTx(idx) {{
      const rows = loadLedger();
      rows.splice(idx, 1);
      localStorage.setItem(STORAGE_KEY, JSON.stringify(rows));
      renderLedger();
    }}
    function clearTx() {{
      localStorage.removeItem(STORAGE_KEY);
      renderLedger();
    }}
    renderLedger();
  </script>
</body>
</html>
"""
    out_path = owner_dir / "gig-factory-kit.html"
    out_path.write_text(doc, encoding="utf-8")
    return out_path
