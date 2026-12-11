# RuleRadar AI 战队 · Ultra 20x 高频永动闭环架构 (`AUTOPILOT_永动闭环架构.md`)

> 为充分释放 **Google AI Ultra 20x** 月度算力（将每日有效产出提升至常规单次的 **2–4 倍**），本项目运行 **4 大永动常驻守护进程（Standing Daemons）**，在严格 `pytest` 回滚护栏下实现高频感知、自动进化与商业弹药持续扩产。

---

## 一、Ultra 20x 高频 4 大永动守护进程

| 守护进程 | 调度周期（每日频次） | 自动执行内容 | 安全与防翻车护栏 |
| :--- | :--- | :--- | :--- |
| **Daemon A · 高频运营感知与履约闭环** | `0 */2 * * *`（**每 2 小时 · 12 次/天**） | 1. 巡检 9 大官方源连通与延迟，捕获新变动；<br>2. 刷新经白名单/HR 黑名单/72h 衰减过滤的公开线索 [LIVE_GIG_LEADS.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/LIVE_GIG_LEADS.md)；<br>3. 汇报真实 `commercial_ready` 状态并更新 [latest_telemetry.json](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/reflections/latest_telemetry.json)；<br>4. 一旦 `.env` 填入 `GEMINI_API_KEY`（并开 `ENABLE_AUTO_NOTIFY=1`），发现新更新自动调 Gemini 4 翻译并推群。 | 未配置 Key 前绝不破坏已有精编快照；未开启 `ENABLE_AUTO_NOTIFY=1` 不外发群消息。 |
| **Daemon B · 高频 PDCA 反思与安全自迭代** | `0 */4 * * *`（**每 4 小时 · 6 次/天**） | 1. 运行多智能体反思工作流 `workflows/run_daily_reflection_loop.py`；<br>2. 更新经验库 [MEMORY_LESSONS.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/reflections/MEMORY_LESSONS.md) 与 [NEXT_ITERATION_BACKLOG.json](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/reflections/NEXT_ITERATION_BACKLOG.json)；<br>3. 自动挑选 **1 项 `safe_local`** 任务落地修改，随后运行 `uv run pytest -v`：**全绿则写入日志并本地提交，失败则立刻 `git checkout -- .` 自动回滚。** | 严禁擅自推公网、改收款码/微信号或绕过人工登录。 |
| **Daemon D · 商业弹药工厂（3 班倒扩产）** | `0 9,15,21 * * *`（**早 9 / 午 15 / 晚 21 · 3 次/天**） | 调用 `workflows/run_content_asset_factory.py` 多智能体并行产出并过现实核查官快检：<br>• **09:00 早班**：当日最新规则小红书图文 + 闲鱼长尾词货架文案；<br>• **15:00 午班**：新接单 Python/HTML 模板蓝图 + 下午茶私域回访激活话术；<br>• **21:00 晚班**：高毛利垂直品类 Google Flow 视频 + Nano Banana 3 商拍 Prompt。 | 所有产出留存在 `factory_outputs/YYYY-MM-DD/`，供老板随时复制发帖接单。 |
| **Daemon C · 周度 CFO 财务与战略进化董事会** | `0 21 * * 0`（**每周日 21:00 · 1 次/周**） | 核算一周真实人民币到账（`uv run ruleradar revenue`）与各引擎 RMB/小时 ROI，淘汰零回报渠道并输出周度进化决议至 `reflections/weekly/`。 | 只认真实到账人民币，不拿虚胖数据粉饰报表。 |

---

## 二、明天交接后一键进入「真收款自动模式」
只需把 [TOMORROW_HANDOFF_清单.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/TOMORROW_HANDOFF_清单.md) 的 5 样东西交给我，下一个 2 小时周期即自动切换为真实 AI 研判与客户群定时推送信使。
