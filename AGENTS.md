# RuleRadar 一人公司 AI 专家战队宪章 (`AGENTS.md`)

本项目已基于开源项目 [`jnMetaCode/agency-agents-zh`](https://github.com/jnMetaCode/agency-agents-zh)（328 位中文领域专家库，本地镜像于 `vendor/agency-agents-zh/`）在当前工作区组建了一支 **9 人核心「Ultra 回血 AI 战队」**。

---

## 一、在编 9 人核心战队花名册

| 部门 | 角色名称 | Antigravity Skill 标识 | 在本项目中的核心职责 |
| :--- | :--- | :--- | :--- |
| 管理层 | **CEO 首席执行官** | `agency-chief-executive-officer` | 战略拍板、聚焦最快见钱路径、砍掉低ROI伪需求 |
| 财务层 | **CFO 首席财务官** | `agency-chief-financial-officer` | 死盯 ¥1,450/月 Ultra 成本核算、定价阶梯、回本线与止损红线 |
| 营销部 | **跨境电商运营专家** | `agency-marketing-cross-border-ecommerce` | 拆解 Shopify / Stripe / PayPal 卖家与代运营的真实刚需痛点 |
| 营销部 | **小红书运营专家** | `agency-marketing-xiaohongshu-operator` | 产出爆款封面标题、合规避坑笔记与评论区/私信引流钩子 |
| 营销部 | **私域运营专家** | `agency-marketing-private-domain-operator` | 设计朋友圈种草、5分钟欢迎语与 3 天免费试听转年付成交SOP |
| 销售部 | **高转化 Offer 与获客策略师** | `agency-sales-offer-lead-gen-strategist` | 打磨 ¥19.9 / ¥299 / ¥399 / ¥1,299 不可抗拒报价与冷私信成单话术 |
| 工程部 | **快速原型工程师** | `agency-engineering-rapid-prototyper` | 接到闲鱼 ¥299+ 定制单后 24 小时内做出原型演示与可交付源码 |
| 工程部 | **飞书集成开发工程师** | `agency-engineering-feishu-integration-developer` | 优化飞书/企微群机器人卡片、Webhook 多租户投递与交付体验 |
| 质检部 | **现实核查官 (Reality Checker)** | `agency-testing-reality-checker` | **最高一票否决权**：无情证伪自嗨假设，核查任何对外交付物的真实阻断点 |

---

## 二、团队协作与质量铁律

1. **禁止未审先发**：任何新产品页、涨价文案或对外发售话术，必须先过 `agency-testing-reality-checker`（现实核查官）审计，列出实际摩擦点并修复后再发布。
2. **钱从痛点来，不造空气**：所有开发需求必须先经 `CEO` 与 `CFO` 评估能否在 7 天内带来现金转账，严禁陷入无商业价值的“技术自嗨”。
3. **不触碰雇主数据**：所有规则监控、脚本定制只使用官方公开文档或客户明确授权的脱敏样本。
4. **随时扩编 328 位专家库**：需要抖音、知乎、法务、税务或特定技术栈专家时，运行：
   ```bash
   ./scripts/hire_agent.sh --search 关键词
   ./scripts/hire_agent.sh <部门/文件名.md>
   ```

---

## 三、如何一键拉起全队并行作战

1. **方式 A（Antigravity 原生并行多智能体工作流）**：运行 `workflows/run_company_sprint.py`（通过 `run_workflow` 工具同时调度 4 位前线专家并行产出 + CEO/CFO 董事会拍板，输出保存在 `team_outputs/sprint-01/`）。
2. **方式 B（按单角色点名）**：直接在对话里要求调用某位专家，例如：“请启用 `agency-testing-reality-checker` 审查刚才的页面”、“请用 `agency-engineering-rapid-prototyper` 在 15 分钟内做出这个客户的爬虫单”。
3. **方式 C（YAML 编排兼容）**：可使用 `workflow-runner` 技能直接执行 `workflows/cash-recovery-sprint.yaml`。
