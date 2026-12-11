# RuleRadar AI 战队 · 永动闭环与自我迭代架构 (`AUTOPILOT_永动闭环架构.md`)

> 本项目已由「一次性 24 小时试运行」升级为**三层永动守护闭环（PDCA Perpetual Autopilot）**：**6 小时感知与执行** + **每日 22:00 多智能体深度反思与安全自迭代** + **每周日 21:00 CEO/CFO 财务进化审计**，并内置**测试不通过自动回滚防线**。

---

## 一、三大永动守护进程（Antigravity Standing Daemons）

| 守护进程 | 调度周期 | 自动执行内容 | 安全边界 |
| :--- | :--- | :--- | :--- |
| **Daemon A · 运营感知与履约闭环** | `0 */6 * * *`（每 6 小时） | 1. 运行 `scripts/trial_heartbeat.py` 检测 9 大官方源连通与延迟；<br>2. 捕获新规则至 `trial_run_24h/new_alerts_detected.json`；<br>3. 若 `.env` 已配置 `GEMINI_API_KEY`，自动执行 `ruleradar sync` 重建网页（配置 `ENABLE_AUTO_NOTIFY=1` 后自动向付费群推送）；<br>4. 刷新过滤后的公开外包线索 `LIVE_GIG_LEADS.md` 与 `reflections/latest_telemetry.json`。 | 未配置 Key 前绝不破坏已有精编快照；未开启 `ENABLE_AUTO_NOTIFY=1` 不主动发群告警。 |
| **Daemon B · 每日 PDCA 反思与安全自迭代** | `0 22 * * *`（每晚 22:00） | 1. 运行 `workflows/run_daily_reflection_loop.py`（现实核查官 + 猎单增长官 + CEO/CFO/COO）；<br>2. 产出 `reflections/daily/YYYY-MM-DD-reflection.md`；<br>3. 去重沉淀新经验至 `reflections/MEMORY_LESSONS.md`，更新 `reflections/NEXT_ITERATION_BACKLOG.json`；<br>4. 自动挑选 **1 项 `safe_local`** 任务落地，跑 `uv run pytest -v`：**通过则本地提交，失败则立刻 `git checkout -- .` 自动回滚**。 | 严禁在无人工授意下推送公网、改动收款信息或执行高风险操作。 |
| **Daemon C · 每周财务与战略进化董事会** | `0 21 * * 0`（每周日 21:00） | 1. 运行 `uv run ruleradar revenue` 核算本周真实现金回款与距 ¥1,450/月缺口；<br>2. 计算四大引擎真实 RMB/小时 ROI，淘汰 0 回报渠道；<br>3. 输出 `reflections/weekly/YYYY-WW-board-review.md`。 | 只认真实入账人民币，绝不拿虚胖流量粉饰报表。 |

---

## 二、明天交接后如何一键切换到「全自动真收款模式」
你只需要把以下 4 项交给我（或按位置填好），6 小时守护进程在下一个整点自动无缝升级：
1. 在 `.env` 填入 `GEMINI_API_KEY=...` 与 `ENABLE_AUTO_NOTIFY=1`
2. 在 `config.json` 替换真实 `contact_wechat` 并放入 `dist/qr-pay.png`
3. 至少录 1 个自测/客户群 Webhook（`uv run ruleradar add-client ...`）
4. 按 `CASH_ACTION_立刻收钱清单.md` 在本地运行 `./scripts/deploy_github.sh --public`

---

## 三、随时查看与暂停控制
- 查看最新遥测与反思：`reflections/latest_telemetry.json`、`reflections/MEMORY_LESSONS.md`、`reflections/ITERATION_CHANGELOG.md`
- 若需暂停或恢复后台定时任务，直接在对话中说「暂停后台守护任务」即可（由 Antigravity `manage_task` 管理）。
