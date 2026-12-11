# 《24小时试运行工程与交付就绪报告》

> **审查对象**：`trial_run_24h/dry_run_proof/`、`trial_run_24h/STABILITY_LOG.md`、`gig_templates/excel_reconcile_starter.py`、`gig_templates/price_monitor_starter.py` 及 `src/ruleradar/` 推群/大模型主链路
> **工程实测结论**：**MVP 交付演示链已真实跑通，可直接用于客户 30 秒验货录屏；但正式推群前需按文末 2 步接线清单注入凭据并注意 4 个代码边界。**

---

## 一、实盘演练与稳定性核验（均已本地实跑复核）

### 1. 基础心跳与单测（`STABILITY_LOG.md` + `pytest`）
- **实测结果**：复跑 `.venv/bin/python -m pytest -q` 通过（**`8 passed in 0.09s`**，覆盖 RSS/Atom 解析、启发式分析、SQLite 去重、飞书/企微 payload 构造、静态站点构建、多租户订阅过滤、对账母版及线索评分）。
- **心跳日志核对**：[STABILITY_LOG.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/STABILITY_LOG.md) 与 [heartbeat_metrics.json](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/heartbeat_metrics.json) 当前记录了 `Cycle-0-Launch`（`2026-12-12 00:40:23 CST`）：9/9 官方源连通（平均延迟 `2106 ms`）、15/15 线索命中、媒体与网页资产（`dist/` 5 份交付物、`owner/` 2 份文件、`trial_run_24h/assets/` 7 张 PNG + 1 条 228KB MP4）完整。
- **工程注意**：目前 `STABILITY_LOG.md` 仅有 `Cycle-0-Launch` **单次启动心跳**，24 小时持续稳定性仍需后续周期性执行 [trial_heartbeat.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/scripts/trial_heartbeat.py) 验证长时运行不漂移。

### 2. 对账演练核验（`excel_reconcile_starter.py`）
- **真实可执行性**：✅ **真实可执行**。实跑：
  ```bash
  .venv/bin/python gig_templates/excel_reconcile_starter.py \
    --orders trial_run_24h/dry_run_proof/sample_shopify_orders.csv \
    --gateway trial_run_24h/dry_run_proof/sample_stripe_payouts.csv
  ```
  退出码 `0`，复现检出 **4 笔差异**（`SH-1003` 差额 50.00、`SH-1005` 漏入账 155.00、`SH-1007` 差额 50.00、`SH-9999` 孤儿入账 -64.00），与 [reconcile_diff.csv](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/dry_run_proof/reconcile_diff.csv) 及 [reconcile_report.md](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/dry_run_proof/reconcile_report.md) 完全一致。
- **可直接用于客户录屏交付的部分**：
  - ✅ **10 分钟极速验货录屏闭环**：输入脱敏双表 CSV → 1 秒生成 UTF-8 BOM (`utf-8-sig`，Windows Excel 打开不乱码) 差异明细 CSV + Markdown 汇总表，天然适配 ¥299-¥599 对账单「先跑样本录屏 30 秒，再拍下开工」转化流程。
  - ✅ **内置脏数据基础容错**：`_load_csv_map` 自动剥离 `,`、`$`、`¥` 并对同 `order_id` 累加，支持 `0.05` 容差过滤。
- **接真实客户单时的 10 分钟改配边界**：
  - CLI 目前未暴露列名参数（`order_key / order_amount_col / gateway_key / gateway_amount_col` 仅在 `reconcile_csv()` 函数签名中默认 `order_id`、`total_amount`、`gross_amount`），且暂不支持 `.xlsx` 直读和多币种分组；接单收到客户 10 行脱敏样本后直接改函数默认列名或加一轮前置转换即可。

### 3. 网页/价格监控演练核验（`price_monitor_starter.py`）
- **真实可执行性**：✅ **核心抓取与幂等去重真实可执行**。实测连续两轮执行：
  ```bash
  .venv/bin/python gig_templates/price_monitor_starter.py --url "https://shopify.dev/changelog/feed.xml" --regex '<title>[^<]+</title>' --state /tmp/verify_monitor_state.json
  ```
  第 1 轮触发变动提醒并落盘 `digest: "acc59630c02e348a"`；第 2 轮立即重跑输出 `No change detected for https://shopify.dev/changelog/feed.xml`，与 [monitor_state.json](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/dry_run_proof/monitor_state.json) 一致。
- **可直接用于客户录屏交付的部分**：
  - ✅ **首次变动触发 + 二次运行静默去重不刷屏** CLI 演示；
  - ✅ 已生成的静态产品门户/毛利计算器/作品集演示图与 12 秒 showcase 视频（[ruleradar_demo_showcase.mp4](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/trial_run_24h/assets/ruleradar_demo_showcase.mp4)）。
- **审查发现的 3 个工程细节（务必在客户真单交付前知悉）**：
  1. **正则先脱标签导致 XML/HTML 标签匹配失效**：[price_monitor_starter.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/gig_templates/price_monitor_starter.py#L23-L25) 先用 `re.sub(r"<[^>]+>", " ", text)` 清除了全部尖括号标签再跑 `re.findall(pattern, clean)`，因此 [run_dry_runs.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/scripts/run_dry_runs.py#L81) 传入 `r"<title>[^<]+</title>"` 时，`monitor_state.json` 中 `"matches": []` 为空，实际退化为 `clean[:4000]` 摘要比对。**录屏若要展示精准提取，请用纯文本/价格正则（如 `\$[0-9]+\.[0-9]{2}`）或先对原始 HTML 匹配**。
  2. **仅限直出页面**：基于 `httpx.get`，遇到 JS 客户端渲染（SPA）或强 Cloudflare 挑战站需切换 Chromium/Playwright。
  3. **飞书/企微 Webhook 健壮性待补齐**：`price_monitor_starter.py` 的 `notify_webhook()` 与主系统 [notifier.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/notifier.py#L208-L216) 均仅调用 `resp.raise_for_status()`，**未校验飞书返回 JSON 的 `code != 0` 或企微 `errcode != 0`**，且未带飞书机器人加签（`timestamp + sign`）及 `429` 重试逻辑；此外 `price_monitor_starter.py` 飞书分支目前发送 `text` 纯文本，主系统 `notifier.py` 发送 `interactive` 消息卡片（标题含 `RuleRadar`）。

---

## 二、明天拿到飞书/企微 Webhook 与 `GEMINI_API_KEY` 后的「最后 2 步接线清单」

基于对 [cli.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/cli.py)、[clients.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/clients.py)、[analyzer.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/analyzer.py) 与 [.github/workflows/daily_radar.yml](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/.github/workflows/daily_radar.yml) 的代码核对，切换到真实推群只需以下 **2 步**：

### 第 1 步：注入 `GEMINI_API_KEY`（+ 老板测试群 Webhook）并验证 Ultra AI 通路
1. **本地接线**：复制 `.env.example` 为 `.env`（已被 `.gitignore` 忽略），填入 `GEMINI_API_KEY`，以及老板自测群的 `FEISHU_WEBHOOK_URL` / `WECOM_WEBHOOK_URL`（仅作自测总群；付费客户不要放进全局 env）。
2. **云端同步**：若尚未推库，执行 `bash scripts/deploy_github.sh <repo>`；随后写入 GitHub Secrets（[daily_radar.yml](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/.github/workflows/daily_radar.yml#L28-L41) 在 `GEMINI_API_KEY` 非空时才会在每日 09:30 UTC / 北京时间 17:30 自动执行 `sync --notify`）：
   ```bash
   gh secret set GEMINI_API_KEY
   gh secret set FEISHU_WEBHOOK_URL   # 可选：老板内部群
   gh secret set WECOM_WEBHOOK_URL    # 可选：老板内部群
   ```
3. **连通自检**：运行 `uv run ruleradar check-ultra`，确认输出 `✅ Ultra Developer API 连通成功！`（走 `gemini-4-hydrogen` / `Interactions API`）。
   - *⚠️ 注意*：`cmd_sync` 默认对已存在于 `data/latest_items.json` 的旧条目直接复用而不重跑大模型，只有**新抓取的条目**或显式加 `--force` 时才触发 `gemini` 分析模式。

### 第 2 步：登记客户 Webhook 并完成首轮安全推群闭环
1. **引导客户配置群机器人安全设置（避坑关键）**：
   - 飞书群自定义机器人若启用「自定义关键词」，请客户填写 **`RuleRadar`**（主系统卡片标题固定含 `RuleRadar 出海合规哨兵 · 每日预警`）；**不要启用「签名校验」**（当前 `notifier.py` 未实现 HMAC-SHA256 `sign` 参数，开启加签会导致飞书接口静默拒收）。
2. **写入本地客户台账（自动按平台 + 风险等级隔离分发）**：
   ```bash
   # 飞书客户示例
   uv run ruleradar add-client --name "客户A" --plan trial_19_9 --paid 19.9 --days 30 \
     --channel feishu --webhook "https://open.feishu.cn/open-apis/bot/v2/hook/xxx" \
     --platforms Shopify,Stripe --min-severity warning

   # 企微客户示例
   uv run ruleradar add-client --name "客户B" --plan agency_1299 --paid 1299 --days 365 \
     --channel wecom --webhook "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxx" \
     --min-severity info
   ```
3. **同步 `CLIENTS_JSON` 到 GitHub Actions + 实推验群**：
   - *⚠️ 必做防漏项*：`data/clients.json` 在 [`.gitignore`](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/.gitignore#L9) 中被忽略，不会随 `git push` 上传！[ClientRegistry.load()](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/clients.py#L55-L66) 在云端无本地文件时会读取 `CLIENTS_JSON` 环境变量。因此每次新增/变更付费客户后必须执行：
     ```bash
     gh secret set CLIENTS_JSON < data/clients.json
     ```
   - 执行首轮真推验证：`uv run ruleradar sync --limit-per-source 5 --notify`（先仅配老板测试群验收飞书交互卡片/企微 Markdown 渲染与平台过滤，再切入客户正式 Webhook；另外 `cmd_sync` 当前调用 `dispatch_webhooks(all_items, clients=active_clients)` 未传 `portal_url`，卡片底部暂不渲染「打开完整合规看板」跳转按钮，如需卡片带看板直链可在上线后补充 `PORTAL_URL` 环境变量传参）。
