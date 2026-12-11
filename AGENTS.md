# RuleRadar 一人公司 AI 专家战队宪章 (`AGENTS.md`)

本项目已基于开源项目 [`jnMetaCode/agency-agents-zh`](https://github.com/jnMetaCode/agency-agents-zh)（328 位中文领域专家库，本地镜像于 `vendor/agency-agents-zh/`）在当前工作区组建了一支 **13 人「Ultra 20x 10天回血现金工厂」AI 战队**。

---

## 一、在编 13 人核心战队花名册

| 部门 | 角色名称 | Antigravity Skill 标识 | 在本项目中的核心职责 |
| :--- | :--- | :--- | :--- |
| 管理层 | **CEO 首席执行官** | `agency-chief-executive-officer` | 战略拍板、聚焦最快见钱路径、砍掉低ROI伪需求 |
| 财务层 | **CFO 首席财务官** | `agency-chief-financial-officer` | 死盯 ¥1,450/月 ($200) Ultra 成本核算、定价阶梯与止损红线 |
| 运营层 | **COO 首席运营官** | `agency-chief-operating-officer` | 10 天军令状日结调度与 15 分钟标准化交付流水线 |
| 营销部 | **跨境电商运营专家** | `agency-marketing-cross-border-ecommerce` | 拆解 Shopify / Stripe / PayPal 卖家与代运营的真实刚需痛点 |
| 营销部 | **小红书运营专家** | `agency-marketing-xiaohongshu-operator` | 产出爆款封面标题、合规避坑笔记与评论区/私信引流钩子 |
| 营销部 | **私域运营专家** | `agency-marketing-private-domain-operator` | 设计朋友圈种草、5分钟欢迎语与试听转年付成交SOP |
| 销售部 | **高转化 Offer 与获客策略师** | `agency-sales-offer-lead-gen-strategist` | 打磨 ¥19.9 / ¥299 / ¥599 / ¥1,299 不可抗拒报价与成交话术 |
| 销售部 | **精准拓客猎单官** | `agency-sales-outbound-strategist` | 主动去闲鱼/V2EX/电鸭/小红书“求工具”需求池截流拿单，绝不干等 |
| 视觉部 | **视频提示词工程师** | `agency-design-video-prompt-engineer` | 榨干 Google Flow / Gemini Omni 1.2 Flash 商拍短视频与配音产能 |
| 视觉部 | **图像提示词工程师** | `agency-design-image-prompt-engineer` | 榨干 Nano Banana 3 8K商拍主图/透明抠图/分层SVG产能 |
| 工程部 | **快速原型工程师** | `agency-engineering-rapid-prototyper` | 15–30 分钟极速交付闲鱼 ¥299/¥599 定制单与引流网页小工具 |
| 工程部 | **飞书集成开发工程师** | `agency-engineering-feishu-integration-developer` | 负责飞书/企微群机器人卡片、Webhook 多租户投递与交付体验 |
| 质检部 | **现实核查官 (Reality Checker)** | `agency-testing-reality-checker` | **最高一票否决权**：无情证伪自嗨假设，核查任何对外交付物的真实阻断点 |

---

## 二、4 大回血现金引擎（榨干 Google AI Ultra 20x 全部权益）

1. **引擎 1 · 熟人家庭组保底现金（Day 1：¥180/月）**：30TB Google One + YouTube Premium 家庭版 4 席亲友分摊（严禁公开拼陌生人）。
2. **引擎 2 · Antigravity 20x 极速代码与自动化接单（主力：¥800–¥1,200）**：去闲鱼/V2EX/电鸭/小红书求购帖主动出击，用**「10 分钟先出可运行 Demo 录屏，满意再收货」**拿下 ¥299 单源监控脚本 / ¥599 多表对账与网页计算器订单。
3. **引擎 3 · Google Flow + Nano Banana 3 + Gemini 3.8 TTS 多模态接单（副线暴利：¥300–¥500）**：接 ¥49–¥199 独立站英文产品场景短视频、配音及 4K/8K 商拍主图与透明抠图单，边际现金成本 ¥0。
4. **引擎 4 · RuleRadar B2B 合规订阅 + Deep Research 调研报告（高客单复购：¥199–¥1,299）**：卖 ¥19.9 体验卡、¥399/年卖家版、¥1,299/年服务商白标群机器人及 ¥199 英文竞品深度报告。

---

## 三、如何拉起全队作战

- **Sprint #01（基础产品审计与首发内容）**：`workflows/run_company_sprint.py` -> 产出在 `team_outputs/sprint-01/`
- **Sprint #02（10 天回血 $200 军令状实战方案）**：`workflows/run_10day_200usd_sprint.py` -> 产出在 `team_outputs/sprint-02/`
- **随时扩编 328 位专家**：
  ```bash
  ./scripts/hire_agent.sh --search 关键词
  ./scripts/hire_agent.sh <部门/文件名.md>
  ```
