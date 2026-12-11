"""All-Hands 24-Hour Trial Launch Audit & Tomorrow Handoff Preparation Workflow."""

from pathlib import Path


ROOT = Path("/Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar")
VENDOR = ROOT / "vendor" / "agency-agents-zh"
TRIAL_DIR = ROOT / "trial_run_24h"
REPORTS_DIR = TRIAL_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def read_persona(rel_path: str) -> str:
    return (VENDOR / rel_path).read_text(encoding="utf-8")


def build_trial_context() -> str:
    stability = (TRIAL_DIR / "STABILITY_LOG.md").read_text(encoding="utf-8") if (TRIAL_DIR / "STABILITY_LOG.md").exists() else "未生成"
    leads = (TRIAL_DIR / "LIVE_GIG_LEADS.md").read_text(encoding="utf-8")[:5500] if (TRIAL_DIR / "LIVE_GIG_LEADS.md").exists() else "未生成"
    reconcile = (TRIAL_DIR / "dry_run_proof" / "reconcile_report.md").read_text(encoding="utf-8") if (TRIAL_DIR / "dry_run_proof" / "reconcile_report.md").exists() else "未生成"
    assets = sorted(
        f"{p.name} ({p.stat().st_size} B)"
        for p in (TRIAL_DIR / "assets").iterdir()
        if p.is_file()
    ) if (TRIAL_DIR / "assets").exists() else []
    return (
        "## 24小时试运行现场实测数据（2026-12-12）\n"
        f"- 媒体与封面资产 (`trial_run_24h/assets/`): {assets}\n"
        f"- 本地电脑资源审计已确认: `gh` CLI 已登录、`gmail/gdrive/gdocs/gsheets/gcalendar` 已连接、Chromium 148 & FFmpeg 9.1 已就绪；"
        "未在本地发现的凭据：`GEMINI_API_KEY`、真实微信号、微信/支付宝收款码图、飞书/企微 Webhook、闲鱼/小红书实名登录态。\n\n"
        f"### 稳定性心跳日志 (STABILITY_LOG.md)\n{stability}\n\n"
        f"### 对账脚本实跑演练结果 (reconcile_report.md)\n{reconcile}\n\n"
        f"### 刚刚抓到的真实公开外包线索 (LIVE_GIG_LEADS.md)\n{leads}\n"
    )


CTX = build_trial_context()

phase("Phase 1: 3大实战部门并行试运行验收与猎单锁定")

eng_persona = (
    read_persona("engineering/engineering-rapid-prototyper.md")
    + "\n\n---\n\n"
    + read_persona("engineering/engineering-feishu-integration-developer.md")
)
sales_persona = (
    read_persona("sales/sales-outbound-strategist.md")
    + "\n\n---\n\n"
    + read_persona("marketing/marketing-cross-border-ecommerce.md")
)
qa_persona = read_persona("testing/testing-reality-checker.md")

eng_prompt = f"""你是【工程与交付质检组（快速原型工程师 + 飞书集成开发工程师）】。

{eng_persona}

---

{CTX}

请审查当前已落盘的 `trial_run_24h/dry_run_proof/` 演练结果、`STABILITY_LOG.md` 及两套母版脚本，输出**《24小时试运行工程与交付就绪报告》**：
1. 验证对账演练与网页监控演练是否真实可执行，哪些部分已可直接用于客户录屏交付；
2. 指出一旦明天老板传入飞书/企微 Webhook 与 `GEMINI_API_KEY`，我们从试运行切换到真实客户推群的最后 2 步接线清单。
"""

sales_prompt = f"""你是【主动猎单突击队（精准拓客猎单官 + 跨境电商运营专家）】。

{sales_persona}

---

{CTX}

请严格基于上面 `LIVE_GIG_LEADS.md` 里的**真实 V2EX 公开线索**（绝不编造不存在的帖子），输出**《首批真实公开线索出击清单》**：
1. 挑出当前最值得老板明天一早出击的 **Top 3 真实线索**（附上原链接、为什么适合我们 15 分钟拿下、以及可直接复制发送的首句破冰回复）；
2. 如果当前 V2EX 节点里高匹配外包单较少，给出明天午休在**闲鱼求购搜索 & 跨境微信群**必须补充搜索的 5 个精准关键词与首句模板。
"""

qa_prompt = f"""你是【现实核查官 (Reality Checker)】。

{qa_persona}

---

{CTX}

请对本次「24小时无人值守试运行启动包」做出冷酷验收结论，输出**《24小时试运行 QA 放行审查书》**：
1. 逐项核对媒体资产（7 张 PNG + 1 条 MP4）、实跑演练、心跳监测是否真实有效；
2. 明确给出 **TRIAL LAUNCH APPROVED** 或阻塞项列表；
3. 重申明天 24 小时满期后，老板必须亲手接棒的底线动作（防止“试运行稳了但人不动还是 ¥0”）。
"""

eng_out, sales_out, qa_out = await parallel(
    [
        ("工程与交付质检组", eng_prompt),
        ("主动猎单突击队", sales_prompt),
        ("现实核查官", qa_prompt),
    ],
    lambda item: agent(item[1], schema={"type": "string"}, role=item[0], model="inherit"),
)

(REPORTS_DIR / "01-engineering-dryrun-audit.md").write_text(eng_out + "\n", encoding="utf-8")
(REPORTS_DIR / "02-live-leads-attack-list.md").write_text(sales_out + "\n", encoding="utf-8")
(REPORTS_DIR / "03-trial-qa-gate.md").write_text(qa_out + "\n", encoding="utf-8")
log("Phase 1 完成：3份试运行审查报告已写入 trial_run_24h/reports/")

phase("Phase 2: COO + CFO 编制明日 00:36 人类交接清单")

exec_persona = (
    read_persona("company/chief-operating-officer.md")
    + "\n\n---\n\n"
    + read_persona("company/chief-financial-officer.md")
)

handoff_prompt = f"""你们是【COO 首席运营官 + CFO 首席财务官】。

{exec_persona}

---

{CTX}

### 各部门试运行验收摘要：
- **工程组**：{eng_out[:2500]}
- **猎单突击队**：{sales_out[:2500]}
- **现实核查官**：{qa_out[:2500]}

请输出最终的**《明日 00:36 试运行满期交接清单 (TOMORROW_HANDOFF_清单.md)》**（Markdown 格式，中文）：
1. **AI 战队这 24 小时已经帮你跑通并备齐的弹药清单**（不重造轮子，直接列文件路径和用途）；
2. **我们核查过你电脑但确实找不到、明天这个时候必须由你亲手交给我们的 5 样东西**（解释每一项交过来后立刻激活什么自动赚钱链路）；
3. **明天交接后 15 分钟内立刻收第一笔钱的顺序**（先熟人家庭组保底 ¥360 → 挂闲鱼图+视频 → 投递真实线索）。
"""

handoff_out = await agent(handoff_prompt, schema={"type": "string"}, role="COO+CFO 交接官", model="inherit")
(TRIAL_DIR / "TOMORROW_HANDOFF_清单.md").write_text(handoff_out + "\n", encoding="utf-8")
log("Phase 2 完成：TOMORROW_HANDOFF_清单.md 已生成")
print("All-hands 24h trial launch verification completed.")
