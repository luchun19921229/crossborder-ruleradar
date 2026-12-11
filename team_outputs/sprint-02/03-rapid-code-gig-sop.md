# 15 分钟榨干 Antigravity 20x 交付 ¥299–¥599 定制单标准化 SOP

> **作战定位**：面向「白天正常上班、每天仅 30–45 分钟可支配时间」的一人公司老板，依托 **Google AI Ultra 20x** 高并发额度与本地母版底座，把闲鱼 / V2EX / 电鸭 / 跨境社群的零散外包需求，压榨成**「2 分钟定界 → 8 分钟 AI 扩写自测 → 5 分钟录屏收款交付」**的标准现金流水线。
>
> **回血算账**：按均价 **¥399/单** 计算，**4 单即可覆盖首月 ¥1,450（\$199.99）Ultra 成本**；每单人类实际动手不超过 **15 分钟**，时间时薪折合 **¥1,196–¥2,396/小时**。

---

## 一、3 类 ¥299–¥599 高频标准化秒交付定制单盘点

聚焦闲鱼（搜“Python 爬虫 / 数据处理 / 飞书机器人 / Excel 自动对账”）、V2EX（`/go/outsourcing`）、电鸭及跨境卖家微信群最常见、**最容易 10 分钟改母版交付**的 3 类需求：

| 类别 | 客单价区间 | 复用的本地母版底座 | 标准化交付物（15 分钟内可交） | 绝对拒接红线（防亏本） |
| :--- | :--- | :--- | :--- | :--- |
| **A. 网页/竞品价格监控 + 飞书/企微机器人告警** | **¥299 – ¥399** | [price_monitor_starter.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/gig_templates/price_monitor_starter.py) | 监控脚本 + 状态哈希去重 + 飞书/企微群卡片告警 + GitHub Actions 定时 YAML 或本地一键运行脚本 | 强反爬滑块/Turnstile 验证码、需登录抢购下单、App 逆向抓包 |
| **B. 跨境平台/多表 CSV/Excel 财务对账与清洗** | **¥399 – ¥599** | [excel_reconcile_starter.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/gig_templates/excel_reconcile_starter.py) | 多表对账脚本 + 差异明细 CSV + Markdown/Excel 报告 + 字段映射配置（可选：飞书群摘要播报或写入多维表格 Bitable） | 索要店铺后台/支付后台账密直连拉数、复杂 ERP 双向实时数据库重构 |
| **C. 独立站/外贸报价、毛利试算 Web 小工具** | **¥399 – ¥599** | [calculator.html](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/dist/calculator.html) | 零依赖单文件 HTML 小工具（双击即用 / 零成本挂 GitHub Pages）+ 品牌定制 + 结果导出/飞书群询盘通知 | 含用户登录注册、在线收单支付、独立后端数据库与 CMS 管理后台 |

### 1. 类型 A：网页/竞品价格与公告监控 + 飞书/企微告警（¥299 起）
- **常见买家画像**：独立站/亚马逊运营（盯竞品改价/断货补货）、外贸/采购（盯原材料/汇率/官网公告）、B 端团队（盯政务/招标/合规页面更新）。
- **母版底座能力**：[price_monitor_starter.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/gig_templates/price_monitor_starter.py) 已内置 `fetch_snapshot`（正则提取 + SHA256 摘要比对）、`notify_webhook`（自动识别飞书 `feishu.cn`/`larksuite.com` 与企业微信 Webhook）及 `run_once` 增量去重。
- **加价点（¥299 → ¥399）**：
  - 基础版 **¥299**：监控 1–3 个公开静态网页，文本变动推飞书/企微文本告警。
  - 升级版 **¥399**：升级为**飞书 Interactive Card 交互消息卡片**（含新旧价格对比 + 一键跳转商品页按钮），附带 **GitHub Actions 免费云端定时配置文件**（客户不用买服务器）。

### 2. 类型 B：跨境平台 / 多表 CSV 财务对账与数据清洗（¥399–¥599）
- **常见买家画像**：Shopify / WooCommerce / TikTok Shop 卖家财务、跨境代运营（订单表 vs Stripe/PayPal/空中云汇结算流水对不上账，尤其 Shopify 部分减免 Waive balance 导致订单状态与流水不一致）。
- **母版底座能力**：[excel_reconcile_starter.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/gig_templates/excel_reconcile_starter.py) 已内置 `_load_csv_map` 与 `reconcile_csv`，支持容差比对、三类异常定性（有单无账、有账无单、金额差异）并自动产出 `reconcile_diff.csv` 和 `reconcile_report.md`。
- **加价点（¥399 → ¥599）**：
  - 基础版 **¥399**：两表（CSV/XLSX）一键比对清洗，兼容 `utf-8-sig` / `gbk` 中文不乱码，输出带高亮差异的 Excel 与汇总报告。
  - 升级版 **¥599**：增加 `mapping.json` 外部表头配置（换表不改代码）、多币种汇率换算，或**自动将异常汇总推到财务飞书群 / 分批写入飞书多维表格 Bitable**（单批 ≤ 500 条并控制频次）。

### 3. 类型 C：独立站 / 外贸报价与毛利 Web 小工具（¥399–¥599）
- **常见买家画像**：外贸业务团队（需要发给客户或内部业务员使用的 FOB/CIF 含税阶梯报价器）、独立站老板（定制版 SKU 定价 + 广告 ROAS + 拒付预留核算页）。
- **母版底座能力**：直接克隆 [calculator.html](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/dist/calculator.html) 的零依赖单文件架构（纯原生 HTML/CSS/JS，本地双击即可运行，无服务器运维成本）。
- **加价点（¥399 → ¥599）**：
  - 基础版 **¥399**：单文件网页计算器 + 客户指定公式/阶梯汇率 + 一键复制文本报价单 / 导出 CSV。
  - 升级版 **¥599**：增加一键生成 PDF 打印视图，或接入**飞书群自定义机器人 Webhook**（业务员/客户点“提交核价”时同步抄送一份明细到飞书群留档；严禁在前端暴露 `app_secret` 等应用凭证）。

---

## 二、接单前 2 分钟「需求定界 4 问」与「防白嫖交付流程」

### 1. 接单前 2 分钟需求定界 4 问（未答全不报价、未确认不开工）

收到咨询后，**30 秒内直接复制以下 4 问发给客户**，用结构化边界锁死工作量：

> **【需求定界 4 问 · 复制发客户】**
> 老板好，为了确保今天就能按一口价给你交付可用工具，请先确认这 4 个问题（发我后我 1 分钟给你出方案和报价）：
> 1. **【输入源】** 你要处理的数据/目标是什么？（请直接发 **1–3 个公开网址**，或发 **2 份脱敏后的 5 行样本表格/现有公式截图**；不接需登录验证码/App 逆向）
> 2. **【输出物】** 最终结果你要什么形式？（① 本地输出 Excel/CSV 报告 ② 飞书/企微群机器人消息提醒 ③ 本地双击打开的网页小工具）
> 3. **【运行方式】** 你打算怎么跑？（① 自己电脑 Mac/Windows 双击一键运行 ② 挂 GitHub Actions 免费云端定时；不含额外购买云服务器费用）
> 4. **【范围锁定】** 本次一口价 **¥[299/399/599]** 仅含上述 1–3 项约定功能，交付后含 **1 次微调 + 7 天内脚本 Bug 免费修**；后续如**新增数据源、换平台重构、加后台/登录系统**按新需求另算，没问题回复「确认」我立刻开始做 Demo！

**接单止损判断表（30 秒内决定接不接）**：
- ✅ **秒接**：公开静态网页 / 清晰 CSV 表头 / 明确 Excel 计算公式 / 客户能提供群机器人 Webhook。
- ❌ **秒拒（或加价转 ¥1,500+）**：客户说“先做出来看看再说”却连 5 行样本表都不肯发；目标网站有强 Cloudflare/滑块验证码；要求做带账号体系和数据库的完整 SaaS 后台。

---

### 2. 15 分钟节奏控制与 6 步「防白嫖交付流程」

把人类精力严格控制在 **15 分钟/单** 以内，其余全部交给 Antigravity 20x 并发跑完：

| 阶段 | 人类耗时 | 动作清单与防白嫖铁律 |
| :--- | :--- | :--- |
| **Step 1：定界收订** | **2 分钟** | 发出「需求定界 4 问」；客户回复「确认」+ 提供样本/URL 后，**闲鱼先拍下待发货（或私域微信先付 30%–50% 定金）**，绝不“空口白做”。 |
| **Step 2：AI 极速扩写** | **2 分钟** | 把客户样本/需求填入下文「万能提示词框架」，直接丢给 Antigravity，让其基于 `gig_templates/` 或 `calculator.html` 母版扩写并自动跑通测试。 |
| **Step 3：脱敏 Demo 录屏** | **4 分钟** | 用脱敏测试数据在本地跑通一次，录制 **15–30 秒清晰录屏**（展示：一键运行 → 控制台成功日志 / 飞书群真实弹出卡片 / 生成的差异 Excel）。<br>**防白嫖红线**：**录屏只展示运行过程和最终输出效果，严禁出镜完整源码、核心逻辑文件和未打码的真实 Webhook/密钥**；Web 工具类只发录屏或带「DEMO 试用版」斜角水印的预览，**不提前发完整 `.html` 源码**。 |
| **Step 4：客户验 Demo** | **1 分钟** | 把 30 秒 Demo 录屏 + 输出结果截图发给客户确认效果（如有字段/文案微调，丢给 Antigravity 2 分钟改完补发截图）。 |
| **Step 5：确认收货 / 结清尾款** | **1 分钟** | 客户在闲鱼**点击确认收货**（或微信转清全款/尾款）。 |
| **Step 6：正式发包 + 记账** | **5 分钟** | 收到款后发送标准化交付压缩包 `delivery_<客户简称>.zip`（内含干净源码 + `.env.example` / `config.example.json` + Mac `run.command` / Win `run.bat` + 小白图解 `README_使用说明.md`），最后在本地运行台账命令：<br>`uv run ruleradar add-client --name "客户简称" --plan custom_gig --paid 399 --days 30 --channel none`<br>`uv run ruleradar revenue` |

---

## 三、交给 Antigravity 一键扩写的「万能需求提示词框架」

每次接单，人类只需**复制下面方框内的提示词，替换 `【】` 中的 4 处客户变量**，直接发给 Antigravity（20x 额度下通常 1 轮直出可用成品 + 测试用例）：

```markdown
你现在是我的【24h 极速代码交付总监（快速原型师 + 飞书集成开发工程师）】。
请在 10 分钟内帮我完成一笔 ¥【299/399/599】 的标准化商业定制单，严禁过度工程化，交付物必须达到“小白客户拿到压缩包就能一键跑通”的标准。

### 一、本次订单变量（按实际填写）
1. **订单类型**：【A. 网页监控+飞书告警 / B. 多表CSV对账清洗 / C. 单文件Web报价计算器】
2. **输出目录**：`/Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/deliveries/【客户拼音简称_日期】/`
3. **复用母版**：
   - 若为 A 类：直接基于 `gig_templates/price_monitor_starter.py` 改造
   - 若为 B 类：直接基于 `gig_templates/excel_reconcile_starter.py` 改造
   - 若为 C 类：直接基于 `dist/calculator.html` 改造
4. **客户具体需求与样本结构**：
   - 【粘贴客户发来的目标 URL / 脱敏 CSV 表头与 3 行样例数据 / 计算公式规则】
   - **告警/输出目标**：【仅本地生成 Excel+Markdown / 推送飞书群文本或卡片 / 推送企微群 / 单文件 HTML】
   - **客户运行环境**：【Windows (.bat) + Mac (.command) 双击运行 / GitHub Actions 定时运行】

### 二、强制工程规范与飞书安全红线（必须全部满足）
1. **代码与配置解耦**：所有可变参数（URL、表头映射、税率、Webhook）抽离到 `config.example.json` 或 `.env.example`，源码中**严禁硬编码任何密钥、`app_secret` 或真实 Webhook**。
2. **健壮性与编码兼容**：
   - HTTP 请求使用 `httpx` 并设置超时与指数退避重试（正确处理 HTTP 429 限流与网络超时）。
   - CSV/Excel 读写默认兼容 `utf-8-sig` 与 `gbk`，金额字段自动清洗千分位逗号与货币符号（`$` / `¥`），防止中文乱码与解析崩溃。
3. **飞书集成规范（如涉及飞书）**：
   - 同时支持测试模式（`--dry-run` 仅打印卡片 JSON 不真实发送）和正式推送模式。
   - 飞书消息卡片必须先在本地做字段完整性校验；所有 API 响应检查 `code != 0` 并给出中文友好报错提示。
   - 如涉及多维表格 Bitable 批量写入，必须按每次最多 500 条分批并加 200ms 间隔。
4. **小白一键交付包结构**（全部生成到上述输出目录）：
   - 核心脚本或单文件 `index.html`
   - `requirements.txt`（精简到最少依赖）或 `pyproject.toml`
   - `run.bat`（Windows 双击自动装依赖/运行）与 `run.command`（Mac 双击运行）
   - `README_使用说明.md`（包含：3 步启动法、配置修改位置、常见报错排查）
   - `tests/test_smoke.py`（使用脱敏假数据自动跑通核心流程的单元测试）

### 三、你完成后的验收动作（缺一不可）
1. 在沙箱中生成一份**脱敏测试数据**，实际运行一遍 `pytest` 和主程序 `--dry-run`（或本地启动命令），确认 **0 报错且输出文件/卡片 JSON 真实生成**。
2. 给我输出一段 **30 秒 Demo 录屏操作指南**（精确到我该敲哪一条命令、打开哪个输出文件或截图哪个画面，确保录屏中不暴露核心源码），以及最终打包成 `.zip` 发给客户的一条 `zip` 命令。
```

---

### 附：3 类订单「30 秒极速填空样例」（直接照抄改字）

1. **A 类（¥299 竞品监控）填空示例**：
   - 订单类型：`A. 网页监控+飞书告警`
   - 需求与样本：`监控 https://example.com/product/xxx 页面的价格（正则 \\$[0-9]+\\.[0-9]{2}）和 Stock 状态字样，每 30 分钟用 GitHub Actions 检查一次，价格或库存变动时发送飞书 Interactive Card（橙色标题，含商品链接、当前价格、抓取时间、跳转查看按钮）。`
2. **B 类（¥499 多表对账）填空示例**：
   - 订单类型：`B. 多表CSV对账清洗`
   - 需求与样本：`对比订单表 orders.csv（字段：Order ID, Total, Currency, Status）和 Stripe 流水表 stripe.csv（字段：Description, Gross, Fee, Net），将 EUR/GBP 按配置汇率折算 USD 后比对差异 > 0.05 的订单，输出带中文表头的 reconcile_diff.xlsx 和摘要 Markdown，并附带 --webhook 参数支持把异常汇总发到飞书群。`
3. **C 类（¥399 外贸报价计算器）填空示例**：
   - 订单类型：`C. 单文件Web报价计算器`
   - 需求与样本：`基于 dist/calculator.html 改写为「某外贸五金厂 FOB/CIF 一键报价器」，输入采购单价(RMB)、装箱数、箱规体积(CBM)、海运费($/CBM)、退税率(%)、目标毛利率(%)，实时算出 FOB 美金单价、CIF 美金单价与单箱总利，支持一键复制英文报价单文本发给客户。`

