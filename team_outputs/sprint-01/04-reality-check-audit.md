# 《无情现实核查审计报告》— RuleRadar 商业变现系统上线前真实性审计

> **审计官**：TestingRealityChecker（现实核查官）
> **评估日期**：2026-12-12
> **目标路径**：`/Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar`
> **生产就绪判定**：**FAILED / NEEDS WORK（严禁按现状直接推流收款）**
> **整体质量评分**：**C+**（本地工程骨架与合规内容质量不错，但**收款闭环、公网可达性、大陆平台合规与生产自动化处于未接通/半残状态**）

---

## 零、实测证据总览（Reality Check Evidence）

在没有任何主观美化前提下，本轮对仓库代码、配置、CLI 状态及 Headless Chromium（1920×1080 / 768×1024 / 375×667）执行了实测：

1. **云端与部署状态**：`git remote -v` 为空，`gh repo view luchun19921229/crossborder-ruleradar` 返回不存在；`.env` 不存在；`data/clients.json` 不存在；`uv run ruleradar revenue` 为 `¥0.00 (0 单)`；`uv run ruleradar check-ultra` 提示未配置 `GEMINI_API_KEY`。
2. **自动化测试与现存数据**：`uv run pytest` 5/5 通过（但仅覆盖单元逻辑，未覆盖网页端到端、剪贴板、真实 API 与 Webhook 连通）；`data/latest_items.json` 中 31 条数据全部为 `analyzer_mode: "curated"`（人工精编演示数据）。
3. **Playwright 无头浏览器实测（`dist/index.html`、`dist/calculator.html`、`dist/promo-cards.html`）**：
   - `index.html` 与 `calculator.html` 加载时全端均报错 `404 http://127.0.0.1:18765/qr-pay.png`。
   - 订阅弹窗（`#subscribeModal`、`#qrModal`）中 `<img src="./qr-pay.png" onerror="this.style.display='none'">` 导致收款码**完全消失（`naturalWidth: 0`, `display: none`）**，仅展示占位字样 `请替换为您的微信号（如：RuleRadar_VIP）`。
   - `promo-cards.html` 在双击打开的 `file://` 协议下点击「一键复制文案」直接抛出未捕获异常：`Failed to execute 'writeText' on 'Clipboard': Write permission denied.`，无提示、未复制；在 `http://127.0.0.1` 下 `index.html` 点击「一键复制微信号」在无剪贴板授权时同样静默失败（无弹窗、无降级）。
   - `dist/promo-cards.html` 第 167 行文案框内存在字面量 `\n` 换行符缺陷，且在 `375×667` 移动端出现 `28px` 横向溢出（`scrollWidth: 403`）。

---

## 一、阻断陌生人明天付钱的 Top 5 致命卡点（按严重程度排序）

### Top 1 [致命 P0]：收款入口全线处于“404 + 占位符 + 剪贴板静默失效”死局
- **证据**：
  - `config.json` 第 46-47 行仍为 `"payment_qr_image": "./qr-pay.png"` 与 `"contact_wechat": "请替换为您的微信号（如：RuleRadar_VIP）"`。
  - `dist/` 目录下无 `qr-pay.png`（实测 `404`）。`site_builder.py:498` 与 `calculator_builder.py:343` 的 `onerror="this.style.display='none'"` 把缺失的二维码悄悄隐藏，弹窗里只剩一句「扫码付款或添加顾问微信」和占位符文本。
  - `site_builder.py:624-627`、`calculator_builder.py:454-457` 与 `promo_builder.py:277-281` 全部依赖 `navigator.clipboard?.writeText(...)` 且没有 `.catch()` 与 `document.execCommand('copy')` 降级。在大陆买家最常使用的**微信内置浏览器、小红书/闲鱼 App WebView、非 HTTPS 页面及本地 `file://` 双击场景**中，一键复制会静默报错或毫无反应。
- **商业后果**：只要今天直接推广，100% 的公域访客点开付费弹窗看到的是**没有二维码 + 假微信号 + 点不动的复制按钮**，转化率直接归零。

### Top 2 [致命 P0]：公网“无网址可发” + GitHub Pages 在大陆移动端打开高概率卡死/被拦
- **证据**：
  - `CASH_ACTION_立刻收钱清单.md` 第 40 行依赖 `./scripts/deploy_github.sh --public` 把 `dist/calculator.html` 与 `dist/index.html` 推上 GitHub Pages 引流，但当前仓库尚未建库推送，且 GitHub Pages 设置需手动开启。
  - 更残酷的现实是：**`*.github.io` 在中国大陆移动网络（尤其微信内打开、小红书导流后用系统/应用内浏览器打开）存在高延迟、间歇性 TLS 阻断或 DNS 污染**；同时微信内置浏览器对未知第三方外链经常弹出风险拦截页。
- **商业后果**：花半天在小红书/微信群引流几十个独立站卖家点计算器，一半人加载转圈打不开，另一半人打开看到未配置页面，白白烧光初始流量窗口。

### Top 3 [高危 P1]：内部“搞钱工作台”会被一起部署到公网 + 交付承诺与实际能力错配
- **证据**：
  - `.github/workflows/daily_radar.yml:50-52` 使用 `actions/upload-pages-artifact@v3` 上传整个 `dist/` 目录，而 `promo_builder.py:12` 把 `promo-cards.html` 也生成在 `dist/` 内。一旦开启公开 GitHub Pages，任何懂行的买家访问 `/promo-cards.html` 都能看到`「老板专用 · 闲鱼 / 小红书极速出单工作台」`和`「榨干 Ultra 20x」`，品牌专业度当场崩塌。
  - `site_builder.py:501` 承诺`「送今日完整合规清单 PDF/MD」`，但项目内只有 `daily-digest.md`，没有任何 PDF 生成逻辑。
  - `PLAYBOOK_回血作战手册.md` 多处写「6 个官方源」，而页面与 `sources.py` 写的是「9 个官方源」，对外口径打架。
  - `promo_builder.py:22` 使用了 `"\\n".join(...)`，导致生成在 `dist/promo-cards.html` 的小红书文案里出现字面量 `\n` 字符；第 66 行硬编码 `"12月跨境独立站必查红线"`，跨月即过时。

### Top 4 [高危 P1]：明日自动同步将“露馅”——演示用精编数据 vs 无人值守降级输出极差
- **证据**：
  - 当前 `dist/index.html` 与 `dist/daily-digest.md` 展示的 31 条高质量中文分析全部来自 `data/latest_items.json` 的 `analyzer_mode: "curated"`（预置精编数据）。
  - 但 `.env` 尚未配置 `GEMINI_API_KEY`，GitHub Secrets 也未设置。只要明天 `daily_radar.yml` 跑起来而 Key 未生效（或默认模型 `gemini-4-hydrogen` / `client.interactions.create` 调用报错），`analyzer.py:188-191` 会静默降级为 `analyze_heuristic()`。
  - 实测 `analyze_heuristic()` 对英文更新的输出为：`title_zh: '【更新速递】Shopify: Waive part of an order ba'`（硬截断单词）以及中英混杂的模板句（`'摘要要点：Merchants can now waive partial balance.。建议相关团队在 立即生效 / 持续关注 前核对...'`）。
- **商业后果**：客户冲着精编样板付了 ¥19.9 或 ¥1,299，第二天群里收到的是半吊子机翻截断垃圾信息，极易立刻要求退款甚至在社群曝光。

### Top 5 [中/高危 P1]：¥19.9 履约链路反经济 + 重复收款记账会覆盖旧账 + 公域引流易触平台封杀
- **证据**：
  - `promo_builder.py:49` 与 `CASH_ACTION_立刻收钱清单.md` 要求每个 ¥19.9 客户都自己去创建飞书/企微群机器人 Webhook 发给你（`"不懂怎么建群机器人我 1 分钟教您"`），随后老板还要手动运行 `uv run ruleradar add-client ...` 并把 `data/clients.json` 整体复制粘贴进 GitHub Secret `CLIENTS_JSON`。**每单 ¥19.9 绑定 10-15 分钟人工客服 + 手动改 Secret，人工时薪低于外包客服**，且在 `--public` 仓库下人工误提交 `data/clients.json` 会直接泄露全量客户群 Webhook。
  - `src/ruleradar/clients.py:43-45` 与 `107-110` 中，`_make_client_id(name, plan)` 仅对 `name::plan` 做哈希并覆盖旧记录。同一位客户二次续费或追加同类 `custom_gig` 定制单时，新记录会**静默覆盖旧记录**，导致 `revenue_summary()` 丢单少算钱。
  - 大陆平台生态风控：`promo_builder.py` 的小红书文案含「评论区扣『避坑』/『计算器』」引导，闲鱼若出现导流微信/二维码极易被限流或下架；且计算器引流到 GitHub Pages 后如果页面被微信拦截，链路直接中断。

---

## 二、责任边界划分（AI 工程师今晚可修 vs 人类老板必须亲自做）

| 类别 | 具体事项 | 涉及文件/环节 | 验证标准 |
| :--- | :--- | :--- | :--- |
| **AI 工程师今晚可直接修掉** | 1. 修复所有页面「一键复制」无降级问题（增加 `.catch()` + `textarea` + `execCommand('copy')` 兼容 `file://` 与微信 WebView） | `site_builder.py`、`calculator_builder.py`、`promo_builder.py` | Playwright 在 `file://` 与 HTTP 下点击复制均成功弹出提示且无 `pageerror` |
| **AI 工程师今晚可直接修掉** | 2. 修复缺失收款码时的静默消失问题（未放图时显示明确警示或引导文案，而非空白） | `site_builder.py`、`calculator_builder.py` | 无图时弹窗显性提示而非静默 `display:none` |
| **AI 工程师今晚可直接修掉** | 3. 将 `promo-cards.html` 移出公开 `dist/` 部署目录（如输出到 `owner_studio/promo-cards.html` 或在部署前剔除），防止商业底牌公网裸奔 | `promo_builder.py`、`daily_radar.yml` | GitHub Pages 构建产物内不再包含 `promo-cards.html` |
| **AI 工程师今晚可直接修掉** | 4. 修复 `promo_builder.py` 字面量 `\\n` 换行 bug、动态月份标题、移动端 375px 横向溢出（`max-width: 100%`） | `promo_builder.py` | 移动端 `overflow_px == 0`，文案框无 `\n` 字面字符 |
| **AI 工程师今晚可直接修掉** | 5. 修正 `clients.py` 重复下单覆盖旧订单金额的记账 Bug（支持追加订单或生成唯一订单 ID） | `src/ruleradar/clients.py`、`tests/test_ruleradar.py` | 同一客户下 2 笔 `custom_gig` 后 `revenue_summary()` 累计两笔金额 |
| **AI 工程师今晚可直接修掉** | 6. 统一全库口径（9 个源、去掉未实现的「送 PDF」改为「完整 Markdown/在线看板」），并增加 `GEMINI_API_KEY` 实测告警（失败时不静默发低质模板给付费客户） | `site_builder.py`、`analyzer.py`、`PLAYBOOK_回血作战手册.md` | 文本检索无自相矛盾；单测覆盖 |
| **人类老板必须亲自操作** | 1. **填入真实微信号并放入真实微信/支付宝收款码** | `config.json` (`contact_wechat`)、`dist/qr-pay.png` | 运行 `uv run ruleradar build-site` 后弹窗可见清晰收款码与真实微信号 |
| **人类老板必须亲自操作** | 2. **在 Google 账号激活 \$100 赠金、生成 `GEMINI_API_KEY` 并实测连通** | `.env`、GitHub Secret `GEMINI_API_KEY` | 运行 `uv run ruleradar check-ultra` 返回 `✅ Ultra Developer API 连通成功` |
| **人类老板必须亲自操作** | 3. **执行建库推流并验证国内手机网络可访问性**（建议补充国内静态托管备用域名，如 Cloudflare Pages 绑定自备域名或 Gitee/EdgeOne Pages，别单吊 `github.io`） | `./scripts/deploy_github.sh --public`、Pages 设置、手机微信实测打开链接 | 用微信扫一扫在手机 4G/5G 下 3 秒内打开看板与计算器 |
| **人类老板必须亲自操作** | 4. **实名在小红书/闲鱼/微信群发帖接单、收款确认并录入熟人拼车** | 闲鱼双链接、小红书图文、朋友圈熟人家庭组、`uv run ruleradar add-client` | 至少发出 1 组帖 + 完成 1 个真实渠道的售前闭环 |

---

## 三、防踩坑警告：最容易导致“白忙活一周一分钱没收到”的 3 个幻觉陷阱

### 陷阱 1：“只要代码写好了、5 个 pytest 全绿，产品就上线了”的工程自嗨幻觉
- **真相**：当前的 `tests/test_ruleradar.py` 全部是本地 Mock/XML 单元测试，没有测过真实网络抓源、没有测过真实 Gemini API Key、没有在微信内置浏览器点开过 `index.html`，甚至连 `qr-pay.png` 和微信号都是空的。**没有真人手机走通「公域看到文案 → 点开工具/看板 → 弹出收款码/复制微信号 → 转账 → 收到推送」全流程，代码写得再漂亮也是 0 收入。**
- **可验证替代动作**：今晚把真实 `qr-pay.png` 和微信号填好、修完复制脚本并部署后，**自己拿另一台手机（或让朋友用微信+闲鱼）在不开任何代理的 4G/5G 环境下走一遍完整下单流程**，截图验证收款码能长按识别、微信号能一键复制、群机器人能收到一条真实推送。

### 陷阱 2：“¥19.9 自动订阅能靠挂着链接自己裂变回本”的被动 SaaS 幻觉
- **真相**：回本目标是 **¥1,450/月**。如果只卖 ¥19.9 体验卡，需要成交 **73 单**；且每单还要教买家建企微/飞书 Webhook、手动改 `CLIENTS_JSON` Secret。对于刚起步、零品牌背书的个人产品，陌生人不可能看了网页直接扫 ¥19.9 然后自己配 Webhook。
- **可验证替代动作**：把精力拆成两条确定性路径——
  1. **确定性止血（48h 内现金落袋）**：优先落实熟人家庭组分摊（4 位亲友 × ¥45/月 = ¥180/月）+ 闲鱼/社群 **¥299+ 定制小单**（直接用现成的 `calculator.html` 当成交案例展示，接 3-5 单即回血 ¥1,000+，远比卖 50 个 ¥19.9 现实）。
  2. **合规哨兵做“免费钩子 / 高客单私聊转化”**：先用每日真实抓取的《今日高危排查清单》（比如 WooCommerce 11.3.2 补丁、Shopify 部分核销对账坑）直接发在跨境卖家群/朋友圈/私信建站代运营老板，**先免费往对方测试群推 3 天**，拿下一个 ¥1,299/年白标群，胜过卖 65 张 ¥19.9 体验卡。

### 陷阱 3：“演示列表里 31 条内容很专业，明天自动跑起来也会一样专业”的数据幻觉
- **真相**：`data/latest_items.json` 里现存的 31 条高水准中文分析是 `curated`（人工精编样板），并非实时跑出来的；而 `.env` 里的 `GEMINI_API_KEY` 还没配，Workflow 里的 `gemini-4-hydrogen` 尚未经过真实线上验证。一旦线上 Key 失效或模型报错，系统会自动回退到粗糙的关键词截断器，直接把粗制滥造文本推给客户群。
- **可验证替代动作**：
  1. 今晚配置好 `.env` 后，强制运行一次 `uv run ruleradar check-ultra` 和针对 1-2 条新抓取条目的 `analyze_with_gemini` 真实调用，确认返回的 `analyzer_mode == "gemini"` 且中文卡片质量达标。
  2. 在 `daily_radar.yml` 与 `notifier.py` 增加硬闸门：**严禁把 `analyzer_mode == "heuristic"` 的未精修粗译内容直接群发给付费客户**，若 Gemini API 调用失败应只向老板自己的告警群报错，避免自砸招牌。

---
**下一步建议**：如果你认可上述审计结果，请先让 AI 工程师按「第 2 节清单」一次性修完 6 项代码/模板缺陷；同时你本人准备 `dist/qr-pay.png`、真实微信号与 `GEMINI_API_KEY`。两者齐备后再复核一次 `verify-before-launch`，通过后即可正式推流。
