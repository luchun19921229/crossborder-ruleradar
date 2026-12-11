# 《明日 00:36 试运行满期交接清单 (TOMORROW_HANDOFF_清单.md)》

> **联合签发**：⚙️ 首席运营官（COO） + 💼 首席财务官（CFO）  
> **基准时点**：2026-12-12 00:43 CST（试运行启动包验收完成；交接目标窗口：明日 00:36 满期后 15 分钟内完成收钱闭环）  
> **核心原则（先说实话，再给动作）**：
> - **COO 运营底线**：如实汇报执行差距，不粉饰报表。`Cycle-0-Launch` 已跑通，但目前本地无 `cron` / `launchd` 定时守护、GitHub 尚未推送上线，且网页监控正则演练存在 `matches: []` 盲区——**未接线前严禁上架“每日 17:30 自动推群”的 ¥19.9 体验卡**，避免收钱后违约退款。
> - **CFO 现金底线**：先把“故事”和“现金流”分开。Google AI Ultra 固定月支出为 **¥1,450/月**（账本基准），交接后前 15 分钟**优先吃零开发风险、零账期的熟人家庭组 ¥360 保底现金**（把净现金缺口从 ¥1,450 直接压到 **¥1,090**），同步用现成对账/计算器资产变现，再用 $100/月官方赠金跑通自动化边际零成本履约。

---

## 一、AI 战队这 24 小时已经帮你跑通并备齐的弹药清单

> 不重造轮子：所有脚本、网页、素材与话术已落盘。下表按**「直接可用」**与**「带边界/QA 提醒」**如实列明路径与用途。

### 1. 可直接变现的网页与获客母版资产

| 弹药类别 | 精确文件路径 | 实测状态与用途说明 | COO/CFO 实战提醒 |
| :--- | :--- | :--- | :--- |
| **老板离线工作台（一键复制话术+封面）** | [promo-cards.html](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/owner/promo-cards.html) | ✅ 完整就绪（本地离线文件，**严禁推公网**）。含 4 张 3:4 比例封面预览与对应小红书/闲鱼一键复制文案。 | 明日上架闲鱼/小红书直接打开此文件复制文案。 |
| **接单交付工具包页面** | [gig-factory-kit.html](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/owner/gig-factory-kit.html) | ✅ 完整就绪。汇总熟人拼车话术与接单推进节奏。 | 配合现金账本做每日回血对照。 |
| **合规雷达主看板（静态站点）** | [index.html](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/dist/index.html) | ⚠️ 首屏可用，9 大官方源 / 31 条动态已生成。 | `contact_wechat` 当前为占位文字、`qr-pay.png` 缺失；注入第 2 节凭据并重跑 `uv run ruleradar build-site` 后即可推上 GitHub Pages。 |
| **独立站毛利&拒付生死线计算器** | [calculator.html](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/dist/calculator.html) | ✅ 核心计算逻辑可用（实测示例净利 `$18.02` / `26.1%` / 保本 ROAS `1.72`），作免费引流钩子。 | 用于跨境卖家群甩截图钩子，引导测算 SKU 保本线。 |
| **服务报价与作品集展示页** | [portfolio.html](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/dist/portfolio.html) | ⚠️ 页面就绪，展示 ¥19.9 / ¥399 / ¥1,299 / ¥299-¥599 四档报价（对应 [config.json](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/config.json)）。 | 同上，替换微信与收款码前勿直接引导陌生人点击付费弹窗。 |

### 2. 封面图、演示截图与展示视频（[trial_run_24h/assets/](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/)）

| 文件路径 | 规格大小 | 实测结论与用法 |
| :--- | :--- | :--- |
| [cover_01_xhs_alerts.png](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/cover_01_xhs_alerts.png) | 720×960 PNG · 343,673 B | ✅ **无截断、可直接发小红书**（引用真实 Cloudflare/WooCommerce/Shopify 条目）。 |
| [cover_02_xhs_calculator.png](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/cover_02_xhs_calculator.png) | 720×960 PNG · 333,597 B | ✅ **无截断、可直接发小红书/卖家群钩子**。 |
| [cover_03_xianyu_19_9.png](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/cover_03_xianyu_19_9.png) | 720×960 PNG · 320,204 B | ⚠️ 图面清晰，但承诺“17:30 准时推群、7天未收到全额退款”。**必须完成第 2 节 Webhook + GitHub Actions 接线后才能上架**。 |
| [cover_04_xianyu_299_custom.png](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/cover_04_xianyu_299_custom.png) | 720×960 PNG · 350,750 B | ✅ **无截断、明日立即可上架闲鱼**（主打 ¥299/¥599 脚本与报表自动化定制）。 |
| [demo_01_ruleradar_portal.png](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/demo_01_ruleradar_portal.png) | 1440×900 PNG · 416,686 B | ⚠️ 桌面首屏图（9 源 / 31 动态 / 4 Critical / 9 Warning），可作闲鱼/私聊配图。 |
| [demo_02_margin_calculator.png](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/demo_02_margin_calculator.png) | 1440×900 PNG · 328,838 B | ⚠️ 数字展示清晰，但底部两个 CTA 按钮在 900px 视口被截断一半，仅用于展示测算面板上半部分。 |
| [demo_03_portfolio_storefront.png](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/demo_03_portfolio_storefront.png) | 1440×900 PNG · 467,222 B | ⚠️ 首屏清晰，底部报价卡片半截断；作辅助展示图用。 |
| [ruleradar_demo_showcase.mp4](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/ruleradar_demo_showcase.mp4) | 1280×720 MP4 · 12.0s · 228,706 B | ⚠️ 仅为 3 张静态 `demo_*.png` 拼接的 12 秒无声幻灯片，**可做闲鱼商品主图视频占位**；真正给定制客户“30 秒验货”时，请用下面对账脚本跑真实终端出报告录屏。 |

### 3. 可立即接单交付的 Python 母版脚本与演练证据

| 弹药类别 | 精确文件路径 | 实测结果与客户变现用法 |
| :--- | :--- | :--- |
| **跨境对账脚本母版（核心王牌）** | [excel_reconcile_starter.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/gig_templates/excel_reconcile_starter.py) | ✅ **100% 真实跑通**。以 [sample_shopify_orders.csv](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/dry_run_proof/sample_shopify_orders.csv) 与 [sample_stripe_payouts.csv](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/dry_run_proof/sample_stripe_payouts.csv) 实测，1 秒检出 **4 笔差异**（`SH-1003` 差 `50.00`、`SH-1005` 漏入账 `155.00`、`SH-1007` 差 `50.00`、`SH-9999` 孤儿入账 `-64.00`），输出 UTF-8 BOM [reconcile_diff.csv](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/dry_run_proof/reconcile_diff.csv) 与 [reconcile_report.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/dry_run_proof/reconcile_report.md)。<br>**接单边界**：目前默认列名硬编码在函数参数（`order_id` / `total_amount` / `gross_amount`），暂不支持 `.xlsx` 直读；拿到客户 10 行脱敏样本后 10 分钟改配即可录屏交货。 |
| **网页/价格监控脚本母版** | [price_monitor_starter.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/gig_templates/price_monitor_starter.py) | ⚠️ **抓取与二次运行去重有效**（实测落盘 [monitor_state.json](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/dry_run_proof/monitor_state.json)），但 [run_dry_runs.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/scripts/run_dry_runs.py) 传入 `<title>[^<]+</title>` 与脚本先脱 HTML 标签冲突导致 `"matches": []`；且 Webhook 未校验飞书 `code != 0` / 企微 `errcode != 0`。接真实价格监控单时改用纯文本价格正则（如 `\$[0-9]+\.[0-9]{2}`）或调整匹配顺序。 |
| **核心引擎与 CLI 记账工具** | [cli.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/cli.py)、[daily_radar.yml](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/.github/workflows/daily_radar.yml)、[deploy_github.sh](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/scripts/deploy_github.sh) | ✅ `pytest` 实测 **`8 passed`**；支持 `check-ultra`、`build-site`、`sync --notify`、`add-client`、`revenue`。云端推群设定为每日 `09:30 UTC`（**北京时间 17:30**），但目前 `git remote` 为空、尚未推库上线。 |
| **试运行心跳与质检档案** | [STABILITY_LOG.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/STABILITY_LOG.md)、[01-engineering-dryrun-audit.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/reports/01-engineering-dryrun-audit.md)、[03-trial-qa-gate.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/reports/03-trial-qa-gate.md) | 实测 `Cycle-0-Launch`（`2026-12-12 00:40:23 CST`）9/9 官方源连通、平均延迟 `2106 ms`。注意 `trial_heartbeat.py` 尚未挂载定时任务，明天交接后若需持续巡检需补调度。 |
| **真实线索雷达与分层出击表** | [LIVE_GIG_LEADS.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/LIVE_GIG_LEADS.md)、[02-live-leads-attack-list.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/reports/02-live-leads-attack-list.md) | ⚠️ 猎单队已完成去伪存真：原始 15 条线索前 9 条中，4 条为招聘、3 条为同行接单，**已拆出 1 条真买方 + 2 条同行溢单合作位 + 5 组闲鱼/微信群补血关键词与首句破冰模板**，直接复制即发。 |
| **48 小时行动与私域成交 SOP** | [CASH_ACTION_立刻收钱清单.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/CASH_ACTION_立刻收钱清单.md)、[sprint-01](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/team_outputs/sprint-01)、[sprint-02](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/team_outputs/sprint-02) | ✅ 完整就绪（含 3 篇小红书图文、72h 私域成交话术、家庭组话术）。 |

---

## 二、核查本机确实缺失、明天必须由你亲手交给我们的 5 样东西

> **审计说明**：本机 `gh` CLI 已登录、`gmail/gdrive/gdocs/gsheets/gcalendar` 已连接、Chromium 148 与 FFmpeg 9.1 已就绪；但以下 **5 项涉及个人资产、付费账户权限与实名风控的凭据在本机均不存在**，AI 无法代办或伪造。

| 序号 | 明天你必须亲手交出的东西 | 获取位置 / 操作方式 | 交过来后立刻激活的自动赚钱链路 |
| :---: | :--- | :--- | :--- |
| **1** | **`GEMINI_API_KEY`**<br>（绑定 Ultra 自带 $100/月赠金） | 登录 [developers.google.com/program](https://developers.google.com/program) 确认激活 Developer Program Premium → 在 [aistudio.google.com/apikey](https://aistudio.google.com/apikey) 用该结算项目生成 Key。 | 写入 `.env`（参考 [.env.example](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/.env.example)）及 GitHub Secret `GEMINI_API_KEY`，运行 `uv run ruleradar check-ultra` 验通后：**① 解除 [daily_radar.yml](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/.github/workflows/daily_radar.yml) 的跳过锁定**（否则云端不跑 AI 研判）；② 用官方 $100/月赠金抵扣模型算力，实现 **0 额外现金成本**产出每日中文化合规告警。 |
| **2** | **你的真实微信号** | 把用于接单加好友的微信号文本发给我们（或直接改 [config.json](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/config.json#L47) 的 `contact_wechat` 字段）。 | 立即替换当前 `"请替换为您的微信号（如：RuleRadar_VIP）"` 占位符并重跑 `uv run ruleradar build-site`，打通 [index.html](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/dist/index.html)、[calculator.html](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/dist/calculator.html)、[portfolio.html](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/dist/portfolio.html) 全站「加微信成交」按钮，**承接 ¥399 年卡、¥1,299 白标、¥299/¥599 定制高客单私域转化**。 |
| **3** | **微信 / 支付宝收款码图** | 导出个人微信或支付宝收款二维码图片，保存至 `dist/qr-pay.png`。 | 自动点亮网页端全部付费弹窗（当前指向不存在的 `./qr-pay.png`），实现**客户浏览计算器/合规看板后当场扫码转账，零沟通摩擦直接收现**。 |
| **4** | **飞书 / 企业微信群 Webhook**（先自测群，后客户群） | 在飞书/企微群创建自定义机器人拿 Webhook URL。**避坑**：飞书安全设置只选自定义关键词 **`RuleRadar`**，**切勿勾选签名校验**（当前 [notifier.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/notifier.py) 未带 `sign` 加签）。 | ① 填入老板自测群验通 `uv run ruleradar sync --limit-per-source 5 --notify`；② 运行 [deploy_github.sh](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/scripts/deploy_github.sh) 推库并同步 `gh secret set CLIENTS_JSON < data/clients.json`；**立即激活每天 17:30 关机自动向 ¥19.9 体验卡 / ¥1,299 服务商群准点推送交付的能力，彻底消除退款违约风险**。 |
| **5** | **闲鱼 / 小红书实名登录态**（手机端本人登录操作） | 手机打开闲鱼、小红书完成本人登录与实名验证（AI 无法替过人脸/风控）。 | 立即激活 **公域冷启动获客 + 被动接单流水线**：把 [cover_04_xianyu_299_custom.png](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/cover_04_xianyu_299_custom.png) 与 [ruleradar_demo_showcase.mp4](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/ruleradar_demo_showcase.mp4) 推上闲鱼（接线完再上 [cover_03_xianyu_19_9.png](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/cover_03_xianyu_19_9.png)），并把 [cover_01_xhs_alerts.png](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/cover_01_xhs_alerts.png) / [cover_02_xhs_calculator.png](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/cover_02_xhs_calculator.png) 发上小红书引流。 |

---

## 三、明天交接后 15 分钟内立刻收第一笔钱的顺序

> **COO 执行节奏 + CFO 现金流优先级**：按**“确定性最高、账期为 0、不依赖技术接线” → “技术接线+公域货架上架” → “精准外包出击”**严格推进，**禁止倒序**。

### ⏱️ 第 0–5 分钟：先拿最稳的熟人家庭组保底现金（目标：¥360，降本 24.8%）
1. **为什么放第一（CFO 决策）**：Google AI Ultra 附带 30TB Google One 云盘 + YouTube Premium 家庭版（可拉 5 位成员，留 1 席自用，出 4 席）。这是 **0 开发、0 退款风险、微信直转 0 账期** 的确定性现金流。按 4 席 × ¥90（参考 [gig_kit_builder.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/gig_kit_builder.py) 与 [05-10day-200usd-war-plan.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/team_outputs/sprint-02/05-10day-200usd-war-plan.md) 设定）即回 **¥360**，立刻把 ¥1,450 月成本缺口压到 **¥1,090**。
2. **动作（严格合规）**：打开 [families.google.com](https://families.google.com) 建家庭组，**仅发给现实中认识的亲友/同事小群**（严禁去闲鱼/贴吧公开拼陌生人，防 Google 风控连坐封号）：
   > 「手头开了个顶配 Google AI Ultra 家庭组，自带 30TB Google One 云盘 + YouTube Premium 无广告（全平台+YT Music），多出 4 个熟人车位，¥90/人分摊，要的直接微信转我拉进组。」
3. **收款立即入账（CFO 纪律）**：每收 1 笔立刻执行记账命令，盯紧回血进度：
   ```bash
   uv run ruleradar add-client --name "家庭组分摊-张三" --plan custom_gig --paid 90 --days 60 --channel none
   uv run ruleradar revenue
   ```

### ⏱️ 第 5–10 分钟：2 步完成技术接线并把闲鱼图文+视频推上架
1. **交接 4 项技术凭据（3 分钟）**：把你的 `GEMINI_API_KEY`、微信号、收款码 `dist/qr-pay.png`、自测群 Webhook 交给我们 / 写入 `.env` 与 [config.json](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/config.json)，执行以下闭环命令完成“本地+云端”双通：
   ```bash
   uv run ruleradar check-ultra
   uv run ruleradar build-site
   uv run ruleradar sync --limit-per-source 5 --notify
   bash scripts/deploy_github.sh --public
   gh secret set GEMINI_API_KEY
   gh secret set CLIENTS_JSON < data/clients.json
   ```
   *(注：推库后在 GitHub 仓库 `Settings -> Pages -> Source` 选择 `GitHub Actions` 即激活免费在线 SaaS 看板链接。)*
2. **打开 [promo-cards.html](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/owner/promo-cards.html) 挂闲鱼（2 分钟）**：
   - **主推链接（立刻上架）**：用 [cover_04_xianyu_299_custom.png](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/cover_04_xianyu_299_custom.png) + [ruleradar_demo_showcase.mp4](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/ruleradar_demo_showcase.mp4) + 附图 [demo_01_ruleradar_portal.png](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/demo_01_ruleradar_portal.png) 上架「¥299 跨境自动化脚本 / 对账工具定制」；
   - **走量链接（确认上一步 `sync --notify` 自测群收到卡片后再上架）**：用 [cover_03_xianyu_19_9.png](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/cover_03_xianyu_19_9.png) 上架「¥19.9 30天体验卡」。

### ⏱️ 第 10–15 分钟：按纠偏后清单投递真实线索（绝不给同行乱发模板）
1. **早间窗口（09:00 前优先）直击 V2EX Top 3 筛选线索**（详单见 [02-live-leads-attack-list.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/reports/02-live-leads-attack-list.md)，严禁再使用原 `LIVE_GIG_LEADS.md` 的通用群发模板）：
   - **🥇 唯一高匹配真买方 — Brix「长期采购」Agent RL 环境**（`t/1263184`，1 回复，建议起步 ¥599）：发定制破冰句，拿现成 [excel_reconcile_starter.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/gig_templates/excel_reconcile_starter.py) + `pytest` 判分器包装成 1 组可重置终端样例验货。
   - **🥈 渠道溢单合作 — FlowKite 工作室**（`t/1263719`，0 回复，命中跨境/Excel/报表）：以**后端脚本外协 / ¥299 起白标交付**切入，吃他不愿接的跨境对账与报表小单。
   - **🥉 渠道模块互补 — 前字节/美团独立站全栈**（`t/1261862`，1 回复，命中独立站/SaaS）：以“独立站订单 vs Stripe/PayPal 自动对账 + 毛利模型”补位其建站客户后端运营需求。
2. **午休补血（12:00–13:30）主攻闲鱼“求购”与跨境卖家群**：
   - 在闲鱼搜索框与跨境微信群检索 5 组高痛点词：**`亚马逊对账` / `FBA利润表` / `亚马逊广告报告` / `TikTok Temu 新规` / `Listing批量处理`**，直接复制 [02-live-leads-attack-list.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/reports/02-live-leads-attack-list.md) 对应首句模板发出，引导对方丢 10 行脱敏表头过来——**拿到样本丢回 Antigravity，15 分钟跑通对账/清洗并录 30 秒真实终端运行视频验货收款**。

---

## 四、COO 交接后常态检查节奏（防止“工具跑稳了，账面还是 ¥0”）

| 检查项 | 指标 & 基线 | 责任人 | 检查节奏与看板 | 偏差升级触发 |
| :--- | :--- | :--- | :--- | :--- |
| **现金回血进度** | 现状 `¥0` → 明日目标 `≥ ¥360`（本月线 `¥1,450`） | 老板（收款）+ CFO（记账） | 每日 21:00 运行 `uv run ruleradar revenue` | Day 1 未满 ¥360，当晚加发 2 个熟人小群 + 闲鱼降槛测款 |
| **17:30 云端推群 SLA** | 现状未上线 → 目标 `100%` 准点送达 | 老板（放密钥）+ 工程组 | 每日 17:35 检查自测群消息 & GitHub Actions 状态 | 17:35 未收到卡片，立即降级手动运行 `uv run ruleradar sync --notify` |
| **线索有效触达** | 现状 `0` 次 → 明日目标 V2EX 3 条 + 闲鱼/卖家群 10 条 | 老板（本人发送） | 明日 13:30 午休复盘回收回复数 | 发出 10 条 0 回复，立即替换首句模板并附 [reconcile_report.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/dry_run_proof/reconcile_report.md) 真实截图 |

