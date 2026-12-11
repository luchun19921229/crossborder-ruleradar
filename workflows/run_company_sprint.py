"""RuleRadar One-Person AI Company — Sprint #01 Parallel Multi-Agent Workflow."""

from pathlib import Path


ROOT = Path("/Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar")
VENDOR = ROOT / "vendor" / "agency-agents-zh"
OUT_DIR = ROOT / "team_outputs" / "sprint-01"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def read_persona(rel_path: str) -> str:
    return (VENDOR / rel_path).read_text(encoding="utf-8")


def build_project_context() -> str:
    config_txt = (ROOT / "config.json").read_text(encoding="utf-8")
    digest_txt = (ROOT / "dist" / "daily-digest.md").read_text(encoding="utf-8")[:4200]
    cash_txt = (ROOT / "CASH_ACTION_立刻收钱清单.md").read_text(encoding="utf-8")[:2600]
    dist_files = sorted(p.name for p in (ROOT / "dist").iterdir())
    return (
        "## 项目当前真实状态上下文\n"
        f"- 项目路径: {ROOT}\n"
        f"- 当前日期: 2026-12-12\n"
        f"- 成本目标: 追回 Google AI Ultra 20x 首月月费 ¥1,450（$199.99/月），并开始净盈利。\n"
        f"- 已有 `dist/` 产物文件: {dist_files}（注意：`dist/qr-pay.png` 尚未放入，`config.json` 中 `contact_wechat` 目前仍是占位符，GitHub Pages 尚未执行最终公开推送）。\n\n"
        f"### config.json\n```json\n{config_txt}\n```\n\n"
        f"### 今日已抓取的真实平台规则摘要 (dist/daily-digest.md 前段)\n{digest_txt}\n\n"
        f"### 当前收钱行动清单 (CASH_ACTION_立刻收钱清单.md 节选)\n{cash_txt}\n"
    )


CTX = build_project_context()

phase("Phase 1: 4位前线专家并行审计与弹药生产")

offer_persona = (
    read_persona("marketing/marketing-cross-border-ecommerce.md")
    + "\n\n---\n\n"
    + read_persona("sales/sales-offer-lead-gen-strategist.md")
)
xhs_persona = read_persona("marketing/marketing-xiaohongshu-operator.md")
private_persona = read_persona("marketing/marketing-private-domain-operator.md")
reality_persona = read_persona("testing/testing-reality-checker.md")

offer_prompt = f"""你是团队的【跨境电商运营专家 + 高转化 Offer 与获客策略师】。严格遵循以下两位专家的人设与方法论开展工作：

{offer_persona}

---

{CTX}

请直接输出一份**可直接用于实战的《Offer 定价重构与高转化私信获客方案》**（Markdown 格式，中文）：
1. 犀利诊断当前四档定价（¥19.9 体验 / ¥399 卖家年卡 / ¥1,299 服务商白标 / ¥299 起定制脚本）哪里定低了或哪里有摩擦，给出最容易让客户当场扫码转账的“主推 Offer + 风险逆转承诺 + 锚点设计”。
2. 写出 **3 套不同场景的冷私信/破冰成交话术**（① 面向 Shopify/WooCommerce 建站代运营老板卖 ¥1,299 白标；② 面向被退货/拒付困扰的独立站老板推计算器+¥19.9体验；③ 面向急需数据抓取/对账脚本的客户卖 ¥299–¥599 极速定制）。
"""

xhs_prompt = f"""你是团队的【小红书运营专家】。严格遵循以下角色定义与爆款方法论工作：

{xhs_persona}

---

{CTX}

请基于我们今晚抓到的**真实官方变更**（WooCommerce 9.8.7–11.3.1 安全补丁 11.3.2、Shopify 订单部分减免 Waive balance 引发 ERP 对账坑、Cloudflare 2027-03 拒签 P-256 CA 密钥、Stripe 2026-12-31 PQC 加密升级）以及 `calculator.html` 计算器，输出 **3 篇明天早晚可直接发布的小红书爆款笔记全案**（Markdown 格式，中文）：
每篇必须包含：
- 3 个备选高点击标题（严格控制 ≤ 20 字，带情绪/数字/痛点冲突）
- 首图大字文案（3:4 封面视觉建议）
- 完整正文（口语化、分段清晰、真实干货、不空洞）
- 5-8 个精准流量标签（#Shopify #独立站 等）
- 评论区置顶神评论钩子 + 私信自动承接/导流微信话术（规避平台违禁词）。
"""

private_prompt = f"""你是团队的【私域运营专家】。严格遵循以下角色定义工作：

{private_persona}

---

{CTX}

用户白天要上班，只能晚上花 20–30 分钟维护私域。请输出一份**极简高效的《微信私域 72 小时收款成交 SOP》**（Markdown 格式，中文）：
1. 客户从闲鱼/小红书加上微信后的 **3 分钟黄金欢迎语**（直接送出价值感 + 引导发群 Webhook 或描述定制需求）。
2. **3 条高转化朋友圈文案**（① 专业背书/真实踩坑告警；② 计算器算账对比图；③ 家庭组/定制交付实录成交晒单模板——标明哪些需要老板自己填入真实截图）。
3. **Day 1 / Day 3 试听转年付逼单话术**（如何把 ¥19.9 体验卡或 3 天免费试听的群，自然转化成 ¥399 或 ¥1,299 转账）。
"""

reality_prompt = f"""你是团队的【现实核查官 (Reality Checker)】。严格遵循以下角色定义工作，绝对不要客套或吹捧，用最冷酷的商业和工程真实性做审计：

{reality_persona}

---

{CTX}

请逐项审查我们目前的整套商业变现系统，输出一份**《无情现实核查审计报告》**（Markdown 格式，中文）：
1. **阻断陌生人明天付钱的 Top 5 致命卡点/摩擦点**（按严重程度排序，结合 `config.json`、`dist/` 现状、`CASH_ACTION_立刻收钱清单.md` 和大陆真实网络/微信/闲鱼生态）。
2. **区分责任边界**：明确标出哪几项缺陷可以由 AI 工程师 tonight 直接改代码/改页面修掉，哪几项必须人类老板本人亲自操作（例如真实微信号、收款码图片、实名发帖与收款确认）。
3. **防踩坑警告**：指出最容易导致“白忙活一周一分钱没收到”的 3 个幻觉陷阱，并给出可验证的替代动作。
"""

offer_out, xhs_out, private_out, reality_out = await parallel(
    [
        ("Offer与跨境策略师", offer_prompt),
        ("小红书运营专家", xhs_prompt),
        ("私域运营专家", private_prompt),
        ("现实核查官", reality_prompt),
    ],
    lambda item: agent(item[1], schema={"type": "string"}, role=item[0], model="inherit"),
)

(OUT_DIR / "01-offer-crossborder.md").write_text(offer_out + "\n", encoding="utf-8")
(OUT_DIR / "02-xiaohongshu-posts.md").write_text(xhs_out + "\n", encoding="utf-8")
(OUT_DIR / "03-private-domain-sop.md").write_text(private_out + "\n", encoding="utf-8")
(OUT_DIR / "04-reality-check-audit.md").write_text(reality_out + "\n", encoding="utf-8")
log("Phase 1 完成：4 位专家报告已写入 team_outputs/sprint-01/")

phase("Phase 2: CEO + CFO 董事会拍板决议")

board_persona = (
    read_persona("company/chief-executive-officer.md")
    + "\n\n---\n\n"
    + read_persona("company/chief-financial-officer.md")
)

board_prompt = f"""你们是团队的【CEO 首席执行官 + CFO 首席财务官】联合董事会。请严格遵循以下两位高管的决策原则与财务纪律：

{board_persona}

---

{CTX}

### 以下是四位前线专家刚刚提交的审计与方案摘要：

#### 1. Offer与跨境策略师报告
{offer_out[:3500]}

#### 2. 小红书运营专家全案
{xhs_out[:3500]}

#### 3. 私域运营专家SOP
{private_out[:3000]}

#### 4. 现实核查官无情审计
{reality_out[:3500]}

---

请召开董事会并输出最终拍板的**《RuleRadar 首周回血 ¥1,450 董事会执行决议》**（Markdown 格式，中文）：
1. **今晚立刻让 AI 工程师修掉的 Top 3 代码/页面/文案硬伤**（只列具体、可立即在代码里改掉的改进点）。
2. **老板本人明天必须亲自完成的 3 个不可外包动作**（按耗时与见钱速度排序，确保总耗时 < 45 分钟）。
3. **7 天现金回血作战日历（Day 1 – Day 7）**，以及 CFO 算清的**精确收款组合公式**（例如：家庭组 ¥180 + 闲鱼定制单 + ¥19.9 体验 + ¥399/¥1,299 订阅如何凑齐并突破 ¥1,450）。
4. **严格止损与转向标准（Kill Criteria）**：如果第 4 天结束仍为 ¥0 陌生人收款，立刻切换什么动作。
"""

board_out = await agent(board_prompt, schema={"type": "string"}, role="CEO+CFO 联合董事会", model="inherit")
(OUT_DIR / "05-ceo-cfo-board-decision.md").write_text(board_out + "\n", encoding="utf-8")

for fname in sorted(p.name for p in OUT_DIR.iterdir()):
    size = (OUT_DIR / fname).stat().st_size
    log(f"Generated {OUT_DIR / fname} ({size} bytes)")
print(f"Sprint #01 completed with {len(list(OUT_DIR.iterdir()))} deliverables in {OUT_DIR}")
