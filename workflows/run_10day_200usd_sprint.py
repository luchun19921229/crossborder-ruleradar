"""RuleRadar One-Person AI Company — Sprint #02: 10-Day $200 (¥1,450) Ultra 20x Cash Factory."""

from pathlib import Path


ROOT = Path("/Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar")
VENDOR = ROOT / "vendor" / "agency-agents-zh"
OUT_DIR = ROOT / "team_outputs" / "sprint-02"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def read_persona(rel_path: str) -> str:
    return (VENDOR / rel_path).read_text(encoding="utf-8")


CONTEXT = f"""## 核心硬约束与资源盘点（2026-12-12）
- **死命令目标**：在 **10 天内（2026-12-12 至 2026-12-21）** 通过 Google AI Ultra 20x（\$199.99/月 ≈ **¥1,450**）赚回 **≥ ¥1,450 真实到账现金**，实现回本并进入净盈利。
- **人类老板约束**：在大陆白天正常上班，**每天仅能投入约 30–45 分钟**（午休/晚间），零粉丝起步，必须符合大陆平台（闲鱼/小红书/微信/V2EX/电鸭）合规与收款习惯。
- **手中拥有的 Ultra 20x 独占重器**：
  1. **Antigravity + Gemini 4 Carbon/Neon (20x 并发额度)**：几乎不撞限流墙，15 分钟即可写出并测通爬虫、数据清洗对账脚本、独立站/外贸网页小工具。
  2. **Google Flow + Gemini Omni 1.2 Flash + Gemini 3.8 TTS**：顶配 AI 电影级短视频 + 多语种配音 + 音乐生成额度。
  3. **Nano Banana 3 (`gemini-nano-banana-3`)**：1K–8K 商拍生图、原生透明背景 PNG 抠图、分层可编辑 SVG、直接高清放大。
  4. **Deep Research Max + \$100/月 GCP/Gemini API 开发者赠金**：零现金成本的云端生产底座与深度英文研究报告能力。
  5. **30TB Google One + YouTube Premium 家庭版**：5 人家庭组共享（仅限现实熟人）。
- **项目已有底座** (`{ROOT}`)：
  - `dist/index.html`（9 源出海合规看板）、`dist/calculator.html`（独立站毛利&拒付生死线计算器）、`owner/promo-cards.html`（封面与文案工作台）。
  - 正在补充 `dist/portfolio.html`（24h 极速定制/作品集接单页）、`owner/gig-factory-kit.html`（10 天收钱控制台）及 `gig_templates/`（10 分钟可改交付的监控/对账母版脚本）。
"""

phase("Phase 1: 4 大现金引擎专家并行出击")

hunter_persona = (
    read_persona("sales/sales-outbound-strategist.md")
    + "\n\n---\n\n"
    + read_persona("sales/sales-offer-lead-gen-strategist.md")
)
multimodal_persona = (
    read_persona("design/design-video-prompt-engineer.md")
    + "\n\n---\n\n"
    + read_persona("design/design-image-prompt-engineer.md")
)
code_persona = (
    read_persona("engineering/engineering-rapid-prototyper.md")
    + "\n\n---\n\n"
    + read_persona("engineering/engineering-feishu-integration-developer.md")
)
reality_persona = read_persona("testing/testing-reality-checker.md")

hunter_prompt = f"""你是团队的【精准拓客猎单官 + 高转化 Offer 策略师】。严格遵循以下角色设定与方法论工作：

{hunter_persona}

---

{CONTEXT}

干等陌生人主动加微信太慢了，必须**主动去已经有钱准备花的需求池里截流拿单**！请输出**《10 天回血 ¥1,450 主动猎单渠道与秒杀成交全案》**（Markdown 格式，中文）：
1. 列出 **5 个今天就能找到真实付费需求的高速需求池**（如：闲鱼精准搜词、V2EX/电鸭外包板块、小红书搜索“求脚本/求工具/求视频/怎么对账”评论区截流、跨境卖家微信群、海外英文零工需求），并按**「从发出到收到第一笔人民币耗时」**从快到慢排序。
2. 给出**「10 分钟先出可运行 Demo 录屏，确认再付钱」**的杀手锏破冰成交话术（含首句开场、确认需求 3 问、发 Demo 逼单话术）。
3. 给出精确可复制的 **闲鱼商品搜索关键词布局**（不要只挂一个词，给出买家真正在搜的长尾词）。
"""

multimodal_prompt = f"""你是团队的【Ultra 多模态视频与商拍变现总监（视频提示词工程师 + 图像提示词工程师）】。严格遵循以下角色定义工作：

{multimodal_persona}

---

{CONTEXT}

绝大多数普通人只有免费或 \$20 套餐，用不起 Ultra 里的 **Google Flow / Gemini Omni 1.2 Flash（电影级短视频）**、**Nano Banana 3（8K/透明PNG抠图/分层SVG）** 和 **Gemini 3.8 TTS（多语种配音）**。请输出**《Ultra 多模态闲置算力 10 分钟变现 SKU 与万能提示词库》**（Markdown 格式，中文）：
1. 设计 **3 个当天就能在闲鱼/跨境圈卖爆的低门槛现金 SKU**（定价在 ¥49–¥199 之间，例如：跨境英文产品展示短视频+配音、电商白底/透明PNG精修与场景图、品牌矢量 SVG Logo/图标包），标明交付周期（≤ 15 分钟）和成本（¥0）。
2. 为每个 SKU 提供**可直接复制改产品名就用的英文 Master Prompt 模板**（分别适配 `gemini-omni-1.2-flash`/Google Flow、Nano Banana 3 和 `gemini-3.8-flash-tts`），以及对应的**闲鱼/小红书接单标题与卖点话术**。
"""

code_prompt = f"""你是团队的【24h 极速代码交付总监（快速原型工程师 + 飞书集成开发工程师）】。严格遵循以下角色定义工作：

{code_persona}

---

{CONTEXT}

请输出**《15 分钟榨干 Antigravity 20x 交付 ¥299–¥599 定制单标准化 SOP》**（Markdown 格式，中文）：
1. 盘点闲鱼 / V2EX / 跨境社群最常见、最容易标准化秒交付的 **3 类 ¥299–¥599 高频定制单**（如：网页/竞品价格监控+飞书/企微机器人告警、跨境平台/多表 CSV 财务对账清洗、独立站或外贸报价/毛利 Web 小工具）。
2. 给出**接单前 2 分钟需求定界 4 问**（防止客户无限加需求导致亏本）以及**防白嫖交付流程**（先发脱敏 Demo 录屏 + 截图 → 确认收货/转账 → 发完整源码压缩包 + 一键运行说明）。
3. 给出交给 Antigravity 一键扩写的**万能需求提示词框架**，确保每单人类介入不超过 15 分钟。
"""

reality_prompt = f"""你是团队的【现实核查官 (Reality Checker)】。严格遵循以下角色定义工作，绝对不要客套：

{reality_persona}

---

{CONTEXT}

请对这份「**10 天用 Google AI Ultra 20x 赚回 \$200（¥1,450）**」的作战计划做最残酷的压力测试，输出**《10 天回血计划压力测试与防翻车指南》**（Markdown 格式，中文）：
1. 在「白天上班 + 每天 45 分钟 + 0 粉丝 + 大陆平台收款」条件下，指出哪 3 件事最容易让 10 天回血失败（给出真实概率判断）。
2. 算清楚比例：**这 ¥1,450 里，有多少应该靠“主动接单交付（代码/视频/图像）+ 熟人分摊”，有多少能指望“被动流量卖 SaaS”**？如果有人幻想靠小红书慢慢涨粉卖 ¥19.9，需要多久？
3. 列出 10 天冲刺中**绝对不能踩的 4 条平台风控与法律红线**（包括账号安全、闲鱼/小红书导流规则、收款与交付纠纷预防）。
"""

hunter_out, multimodal_out, code_out, reality_out = await parallel(
    [
        ("主动猎单与报价官", hunter_prompt),
        ("多模态变现总监", multimodal_prompt),
        ("极速代码交付总监", code_prompt),
        ("现实核查官", reality_prompt),
    ],
    lambda item: agent(item[1], schema={"type": "string"}, role=item[0], model="inherit"),
)

(OUT_DIR / "01-outbound-hunter-channels.md").write_text(hunter_out + "\n", encoding="utf-8")
(OUT_DIR / "02-multimodal-flow-gig-kit.md").write_text(multimodal_out + "\n", encoding="utf-8")
(OUT_DIR / "03-rapid-code-gig-sop.md").write_text(code_out + "\n", encoding="utf-8")
(OUT_DIR / "04-10day-reality-stress-test.md").write_text(reality_out + "\n", encoding="utf-8")
log("Phase 1 完成：4 份 10天回血专项报告已写入 team_outputs/sprint-02/")

phase("Phase 2: CEO + CFO + COO 10天¥1,450军令状作战图")

exec_persona = (
    read_persona("company/chief-executive-officer.md")
    + "\n\n---\n\n"
    + read_persona("company/chief-financial-officer.md")
    + "\n\n---\n\n"
    + read_persona("company/chief-operating-officer.md")
)

exec_prompt = f"""你们是团队的【CEO + CFO + COO 联合战时指挥部】。严格遵循以下三位高管的决策原则与运营纪律：

{exec_persona}

---

{CONTEXT}

### 四位前线总监刚刚提交的专项方案摘要：

#### 1. 主动猎单与报价官
{hunter_out[:3200]}

#### 2. 多模态变现总监（Google Flow / Nano Banana 3 / TTS）
{multimodal_out[:3200]}

#### 3. 24h 极速代码交付总监
{code_out[:3000]}

#### 4. 现实核查官压力测试
{reality_out[:3200]}

---

请直接拍板并输出**《Google AI Ultra 20x · 10 天回血 \$200（¥1,450）战时军令状》**（Markdown 格式，中文）：
1. **4 大现金引擎精确配比**（合计 ≥ ¥1,500，明确每一块钱从哪个 SKU、哪个渠道、多少单里来）。
2. **Day 1 至 Day 10 逐日执行排期表**（每天人类老板严格控制在 ≤ 45 分钟，写清「今天去哪找单 → 用哪个工具 15 分钟产出 → 怎么收钱入账」，以及当日累计现金目标线）。
3. **Day 3 / Day 6 战时调度与切换机制**：如果某条引擎第 3 天或第 6 天没见钱，立刻把算力和时间全切到哪条高出单引擎。
4. **老板今晚睡前 15 分钟启动指令**：最浓缩的 3 个动作，今晚做完明天一早就能开始收单。
"""

exec_out = await agent(exec_prompt, schema={"type": "string"}, role="CEO+CFO+COO 战时指挥部", model="inherit")
(OUT_DIR / "05-10day-200usd-war-plan.md").write_text(exec_out + "\n", encoding="utf-8")

for fname in sorted(p.name for p in OUT_DIR.iterdir()):
    size = (OUT_DIR / fname).stat().st_size
    log(f"Generated {OUT_DIR / fname} ({size} bytes)")
print(f"Sprint #02 completed with {len(list(OUT_DIR.iterdir()))} deliverables in {OUT_DIR}")
