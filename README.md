# RuleRadar 出海合规哨兵与 24h 极速交付套件

> 单一架构、单一报价源（`config.json`）、单一账本（`data/clients.json`）、单一无冲突巡检流水线。  
> 专注用 **9 大跨境官方一手源监控** + **¥299/¥599 现成 Python 脚本交付母版**，以最低人工耗时稳定变现、对冲 Google AI Ultra（¥1,450/月）订阅成本。

---

## 一、核心目录结构

- `src/ruleradar/`：核心引擎（抓源、Gemini 结构化研判、飞书/企微严格校错推送、按月分账客户注册表、精简共享 HTML 门户生成）。
- `gig_templates/`：可直接改写交货收款的标准化脚本母版：
  - `price_monitor_starter.py`（竞品/公告监控 + 群机器人推送，自动剥离 `<script>/<style>` 噪点并保证推送成功后再推进状态）
  - `excel_reconcile_starter.py`（跨境订单 vs 支付网关 CSV 对账，支持 GBK/UTF-8、自定义列名参数、货币符号/括号负数容错）
- `scripts/`：
  - `autopilot_tick.py`：带非阻塞文件锁的单通道巡检脚本（单次抓 9 源、增量 Gemini 同步、严格过滤 V2EX `/go/outsourcing`、同步重建站点与遥测指纹）
  - `scout_live_gigs.py`：仅扫 `/go/outsourcing` 的严格过滤器（拦截全职 HR、重型标书与灰产，不自动编造假话术）
  - `setup_team.py`：配置 4 个核心实用 AI 角色（CFO、跨境营销、快速原型、现实核查）
  - `render_sales_assets.py`：本地无头浏览器生成 3:4 引流封面与桌面 Demo 截图
- `workflows/run_ops_review.py`：基于 `state_fingerprint` 的零空转复盘流（无真实数据变化时跳过 LLM 调用；输出需通过 Reality Checker 审核才落盘）。

---

## 二、统一报价口径（唯一数据源：`config.json`）

| SKU / 套餐 | 统一报价 | CLI 入账 `--plan` |
| :--- | :--- | :--- |
| 熟人家庭组分摊 | `¥45/月（季付 ¥120）` | `family_split` |
| RuleRadar 30天体验卡 | `¥19.9/首月` | `trial_19_9` |
| 独立站卖家专业版 | `¥399/年` | `pro_399` |
| 建站代运营 / ERP 白标版 | `¥1,299/年` | `agency_1299` |
| 英文商拍短视频 / 3张4K抠图 | `¥99/套` | `visual_pack` |
| 海外竞品/合规深度调研报告 | `¥199/份` | `report_199` |
| 单源竞品监控 + 群告警脚本 | `¥299 一口价` | `custom_299` |
| 多表财务对账 / 定制 Web 工具 | `¥599 一口价` | `custom_599` |

---

## 三、常用命令

```bash
# 安装 / 同步依赖
uv sync

# 检查 Gemini Ultra Developer Key 连通性
uv run ruleradar check-ultra

# 抓源 + 严格 LLM 研判 + 增量推群（无新增不打扰客户）
uv run ruleradar sync --limit-per-source 4 --require-llm --notify

# 从当前快照与 config.json 重建 dist/ 与 owner/
uv run ruleradar build-site

# 真实收款入账并查看本月回血进度
uv run ruleradar add-client --name "客户名" --plan custom_299 --paid 299 --channel none
uv run ruleradar revenue

# 执行一次单通道巡检心跳
uv run python scripts/autopilot_tick.py --label "Manual-Check"

# 运行测试套件与母版冒烟验证
uv run pytest -v
uv run python scripts/run_dry_runs.py
```

---

## 四、上线与自动闭环仍需你手动补齐的 4 项外部配置

1. **`.env` 中的 `GEMINI_API_KEY`**（在 [aistudio.google.com/apikey](https://aistudio.google.com/apikey) 绑定 Ultra 自带 \$100 赠金项目生成；开启真推送需再加 `ENABLE_AUTO_NOTIFY=1`）。
2. **`config.json` 中的 `contact_wechat`**（替换掉占位提示，否则页面复制按钮复制的是占位文本）。
3. **`dist/qr-pay.png`**（放入你本人的微信/支付宝收款码截图，勿包含敏感个人信息外泄）。
4. **GitHub 仓库（如需关机云端自动跑）**：运行 `./scripts/deploy_github.sh --public` 并在仓库 Settings → Pages Source 选 `GitHub Actions`，同时配置 `GEMINI_API_KEY` 等 Secrets。
