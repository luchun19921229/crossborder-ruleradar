# 《RuleRadar 首周回血 ¥1,450 董事会执行决议》

- **决议日期**：2026-12-12
- **联合董事会**：CEO（首席执行官）× CFO（首席财务官）
- **当前真实基线**：`uv run ruleradar revenue` = **¥0.00（0 单）**；`dist/qr-pay.png` 缺失（404）；`contact_wechat` 为占位符；`.env` 与云端 `GEMINI_API_KEY` 未配置；GitHub 公开仓库与 Pages 未推送。
- **本周期唯一头号优先级（有且只有一个）**：**至 2026-12-19（第 7 天 22:00），微信/支付宝真实到账现金 ≥ ¥1,450**，全额覆盖 Google AI Ultra 20x 首月月费（\$199.99/月）并实现正现金流。
- **为了它暂缓/不做的事（战略取舍）**：
  1. **暂缓**在小红书、Web 端继续吹嘘未开发的 PDF 导出、新增第 10+ 个数据源或做重型 SaaS 后端；
  2. **砍掉**「先免费试听 3 天再付费」的模糊话术（直接击穿 ¥19.9 首单转化）；
  3. **严禁**以「¥19.9 走量 73 单」作为主回本假设（兼职日均仅 25 分钟，纯属数学幻觉与客服灾难）；
  4. **严禁**在闲鱼/贴吧拉陌生人拼 Google 家庭组（单向门风控红线，封号即损失 \$200 主账号与 \$100 赠金）。

> **董事会边界声明**：本决议为内部经营与资本配置决策框架，不构成持牌法律、税务、审计或投资执业意见；涉税务/主体合规请转交持牌专业顾问。

---

## 一、今晚立刻让 AI 工程师修掉的 Top 3 代码 / 页面 / 文案硬伤

**CEO 判定**：全部属于**双向门技术债与单向门信任漏洞**，今晚 30 分钟内必须由 AI 工程师改完并重跑 `uv run ruleradar build-site` 与 `uv run pytest`，明天一早才能放流量。

### 硬伤 1 [P0]：收款弹窗“自杀式隐藏” + 剪贴板静默失效 + 虚假 PDF 承诺
- **问题根因**：
  - [site_builder.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/site_builder.py#L498) 与 [calculator_builder.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/calculator_builder.py#L343) 中收款码均设置了 `onerror="this.style.display='none'"`，导致 `./qr-pay.png` 缺失时静默消失；
  - [site_builder.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/site_builder.py#L624-L627)、[calculator_builder.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/calculator_builder.py#L454-L457) 与 [promo_builder.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/promo_builder.py#L280) 全部裸调 `navigator.clipboard?.writeText(...)`，无 `.catch()` 与 `document.execCommand('copy')` 降级，在微信/小红书/闲鱼内置浏览器及 `file://` 下直接失效；
  - [site_builder.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/site_builder.py#L501) 写明 `送今日完整合规清单 PDF/MD`，但仓库仅有 `daily-digest.md`，无任何 PDF 生成逻辑。
- **立刻修改指令**：
  1. 去掉 `onerror="this.style.display='none'"`，改为图裂时显示高对比度降级提示框（引导复制微信号直接转账），同时确保明天上线前放入真实 `dist/qr-pay.png`。
  2. 抽取通用 `copyTextWithFallback(text, successMsg)`：优先 `navigator.clipboard.writeText`，失败或无权限时自动降级到隐藏 `<textarea>` + `document.execCommand('copy')`，再失败则弹窗选中文本提示手动长按复制。
  3. 将 [site_builder.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/site_builder.py#L501) 的 `PDF/MD` 改为 `网页/Markdown 版`，消除无法交付的承诺。

### 硬伤 2 [P0]：内部“搞钱工作台”即将裸奔上公网 + `promo-cards.html` 换行与移动端溢出 Bug
- **问题根因**：
  - [.github/workflows/daily_radar.yml](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/.github/workflows/daily_radar.yml#L50-L56) 直接把整个 `dist/` 目录上传并发布至 GitHub Pages，而 [promo_builder.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/promo_builder.py#L11-L12) 把老板内部的 `promo-cards.html`（含“老板专用”“榨干 Ultra 20x”文案）生成在 `dist/` 内；
  - [promo_builder.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/promo_builder.py#L22) 误写 `"\\n".join(...)` 导致文案中出现字面量 `\n`；第 66 行硬编码 `"12月跨境独立站必查红线"`；移动端 `375px` 存在横向溢出。
- **立刻修改指令**：
  1. 将 `build_promo_studio` 输出路径移出 `dist/`（如改到 `owner/promo-cards.html` 并在 `.gitignore` 忽略，或保留本地同时在 [daily_radar.yml](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/.github/workflows/daily_radar.yml#L49-L53) 上传 Pages 前强制执行 `rm -f dist/promo-cards.html`），确保公网绝对访问不到内部工作台。
  2. 将 `promo_builder.py` 第 22 行 `"\\n".join(...)` 修复为 `"\n".join(...)`；第 66 行改为动态月份（从当前日期或 `items` 日期生成）；为外层容器和文本框补充 `max-width: 100%; box-sizing: border-box; overflow-x: hidden;` 修复 375px 溢出。

### 硬伤 3 [P0]：Offer 定价与 CTA 逻辑自杀 + 明日无人值守同步覆盖精品数据风险
- **问题根因**：
  - [config.json](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/config.json#L32-L48) 中 `cta_note` 写「先免费试听 3 天」，直接劝退本来愿付 ¥19.9 的客户；`pricing_custom` 写「¥299 起」引发“低质白嫖 + 怕后期乱加价”双杀；要求小白用户自己配 Webhook 门槛过高；
  - 若 GitHub Actions 明日 17:30 运行时未配置 `GEMINI_API_KEY`，[analyzer.py](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/src/ruleradar/analyzer.py#L94-L128) 会静默降级为 `analyze_heuristic`，把当前 31 条高质量精编内容覆盖成“28 字符英文截断 + 模板废话”。
- **立刻修改指令**：
  1. 重写 [config.json](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/config.json) 文案：
     - `cta_note` 改为：`「拍下 ¥19.9 当天免费代配群机器人（3分钟搞定，无需店铺账密）；7天内未收到真实官方更新全额退款。」`
     - `pricing_custom` 改为双档一口价：`「¥299 单源监控脚本 / ¥599 多平台财务对账工具（一口价无加价 · 先看录屏再收货）」`
     - `pricing_agency` 补充锚点与代配承诺：`「原价 ¥2,499/年 · 早鸟前 5 席 ¥1,299/年（包远程代配 + 每日可直转客户群的排查话术）」`
  2. 在 [daily_radar.yml](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/.github/workflows/daily_radar.yml#L27-L35) 增加守卫：若 `GEMINI_API_KEY` 为空，禁止以纯 `heuristic` 降级结果覆写 `data/latest_items.json` 并推送 Pages，宁可保留当日有效快照并发出运维告警，守住首批流量转化质量。

---

## 二、老板本人明天必须亲自完成的 3 个不可外包动作（总耗时 40 分钟）

**CEO 节奏铁律**：全部安排在明天（Day 1）碎片时间完成，按「先落袋现金 → 再修水龙头 → 最后开公域闸门」排序，总耗时 **< 45 分钟**。

1. **动作 1（10 分钟 · 当天见钱 ¥180）：建立 Google 家庭组并收齐熟人拼车款**
   - **执行**：打开 `families.google.com`，仅向**现实中认识的 4 位亲友/同事**发送拼车消息（YouTube Premium + 大容量 Google One 云盘，**¥45/月** 或 **¥120/季**）。
   - **记账**：收到转账后立刻运行 `uv run ruleradar add-client --name "家庭组-某人" --plan custom_gig --paid 45 --days 30 --channel none`。
   - **不可违背红线**：严禁在闲鱼、小红书或陌生群拉陌生人拼家庭组（防连坐封号）。

2. **动作 2（15 分钟 · 打通收款与 \$100 免费算力底座）：替换真码 + 激活 Key + 推公网**
   - **执行**：
     1. 截取真实微信/支付宝收款码存为 `dist/qr-pay.png`，把 [config.json](file:///Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar/config.json#L47) 的 `contact_wechat` 改为真实微信号，执行 `uv run ruleradar build-site`。
     2. 用 Ultra 账号登录 `developers.google.com/program` 激活 \$100/月赠金，在 `aistudio.google.com/apikey` 生成 `GEMINI_API_KEY` 写入 `.env` 并跑通 `uv run ruleradar check-ultra`。
     3. 运行 `./scripts/deploy_github.sh --public` 推送代码，在 GitHub 设置 `GEMINI_API_KEY` Secret 并开启 Pages（注意：`*.github.io` 在大陆微信内打开易卡顿，后续微信私域主要以**长图/离线 HTML 计算器文件或诊断截图**直发为主，Pages 链接作桌面验证备选）。

3. **动作 3（15 分钟 · 打开陌生人获客漏斗）：上架闲鱼双链接 + 发小红书首日 2 篇核心笔记**
   - **执行**：
     1. 本地浏览器打开修复后的 `owner/promo-cards.html`（原 `dist/promo-cards.html`），截封面图并复制重构后文案上架闲鱼双链接：**链接 A（¥19.9 30天合规群哨兵·包代配）** + **链接 B（¥299/¥599 一口价跨境自动化/对账脚本）**。
     2. 按小红书运营全案发布首日最核心的 **2 篇**高意向笔记（**午间发「Shopify 部分减免引发 ERP 对账暗坑」**打高客单痛点 + **晚间发「独立站毛利&拒付生死线计算器」**钩评论私信），避开所有微信/VX/闲鱼/转账敏感词，在评论区置顶关键词钩子转私信导流微信。

---

## 三、7 天现金回血作战日历与 CFO 精确收款组合公式

### 1. CFO 现金核算与收款组合公式

> **CFO 财务纪律声明**：Google Developer Program 赠送的 **\$100/月** 属于**非现金算力抵扣券**（仅减少云/API 现金支出，无法提现），**不计入回本收入**；熟人季付预收款按权责仅将**首月归属部分（¥180）**计入单月回本，不拿预收款粉饰单月盈利。

- **刚性回本线**：`¥1,450.0`（\$199.99/月）
- **确定性保底冲减**：`4 席家庭组 × ¥45/月 = ¥180.0`
- **剩余陌生人硬现金缺口**：`¥1,450.0 - ¥180.0 = ¥1,270.0`

**三套可执行收款组合公式（首周以方案 A 为基准靶心，方案 B 为加速上限）**：

| 收入构成 | 方案 A：基准稳健组合（不靠大单） | 方案 B：B端加速组合（1单白标破局） | 方案 C：纯定制兜底组合（零订阅） |
| :--- | :---: | :---: | :---: |
| ① 熟人家庭组（4席 × ¥45/月） | ¥180.0 | ¥180.0 | ¥180.0 |
| ② 30天体验卡（¥19.9 包代配） | 3 单 = ¥59.7 | 3 单 = ¥59.7 | 0 单 = ¥0 |
| ③ 一口价定制（¥299 单源 / ¥599 对账） | 1×¥299 + 1×¥599 = ¥898.0 | 1×¥299 = ¥299.0 | 1×¥299 + 2×¥599 = ¥1,497.0 |
| ④ 独立站专业版（¥399/年） | 1 单 = ¥399.0 | 0 单 = ¥0 | 0 单 = ¥0 |
| ⑤ 服务商白标早鸟版（¥1,299/年） | 0 单 = ¥0 | 1 单 = ¥1,299.0 | 0 单 = ¥0 |
| **首周总现金回款** | **¥1,536.7** | **¥1,837.7** | **¥1,677.0** |
| **扣除 ¥1,450 后净现金盈余** | **+¥86.7（回本率 106.0%）** | **+¥387.7（回本率 126.7%）** | **+¥227.0（回本率 115.7%）** |

**CFO 关键洞察**：**¥299 / ¥599 一口价自动化定制 + ¥399 / ¥1,299 年度订阅**才是击穿 ¥1,270 缺口的真正引擎（每小时净产出 ¥300–¥600）；**¥19.9 体验卡的唯一战略作用是“付费筛选器”**，绝不允许为它投入超过每单 5 分钟的人工沟通。

---

### 2. 7 天现金回血作战日历（Day 1 – Day 7，日均人工 ≤ 25 分钟）

| 日期 | 核心目标 | 关键动作（严格卡点在 20:30–20:55 处理） | 当日现金/里程碑验收标准 |
| :--- | :--- | :--- | :--- |
| **Day 1** (12/12-13) | **基建封堵 + 熟人破冰 + 漏斗上架** | 工程师修掉 Top 3 硬伤；老板完成动作 1–3（家庭组、真码/Key/Pages、闲鱼双链接+小红书 2 篇）。 | `revenue` ≥ **¥180**；`check-ultra` 通过；收款弹窗实测可用。 |
| **Day 2** (12/14) | **首波引流接水 + 私域破冰** | 午休/晚间回复小红书「对账」「计算器」评论并转微信；发私域黄金欢迎语（直发离线 HTML 计算器/今日 4 条高危图）+ 第 1 条朋友圈。 | 沉淀 ≥ **5 位**精准跨境卖家微信；力争出首单 ¥19.9 或 ¥299 线索。 |
| **Day 3** (12/15) | **痛点强转化（脚本 + 体验）** | 补发第 3 篇小红书（Woo/Stripe 技术排雷）；发第 2 条朋友圈（毛利计算器实测对比）；对前两日入池卖家推进 **¥299/¥599 一口价定制**或 **¥19.9 包代配**。 | 陌生人首单破零；确认 ≥ 1 个定制需求或 2 单 ¥19.9。 |
| **Day 4** (12/16) | **⚡ 中期生死审计日（Kill Gate）** | 晚 21:00 CFO 核算 `uv run ruleradar revenue`。若陌生人收款 > ¥0，加推建站服务商 ¥1,299 白标话术；**若陌生人收款 = ¥0，当场执行第 4 节转向协议**。 | **审计闸门**：决定「继续放大」还是「立刻切道」。 |
| **Day 5** (12/17) | **AI 20x 算力极速交付收款** | 用 Ultra 20x 在 15–30 分钟内完成首单定制代码+录屏验收，收款 ¥299/¥599；顺势向定制客户/试听群推出「早鸟 ¥1,299 白标 / ¥399 年卡」。 | 累计现金突破 **¥800–¥1,100**，交付录屏无报错。 |
| **Day 6** (12/18) | **案例背书二次收割** | 发第 3 条朋友圈（脱敏真实交付录屏截图 + 一周高危规则盘点）；1v1 触达前 5 天所有“已读不回”的卖家做 7 天前最后一次收口。 | 累计现金突破 **¥1,200+**。 |
| **Day 7** (12/19) | **首周关账与盈亏复盘** | 核对 `data/clients.json` 全部到账记录；统计各渠道（闲鱼 vs 小红书 vs 熟人）单位时间 ROI；决定第 2 周资源倾斜方向。 | 真实到账 **≥ ¥1,450**（达标则进入净盈利周）。 |

---

## 四、严格止损与转向标准（Kill Criteria）

**CEO × CFO 联合铁令**：绝不允许在没有现金反馈的方向上靠“自我感动”消耗完整个月。

### 1. 第 4 天生死闸门（2026-12-16 21:00）
- **触发条件**：除熟人家庭组外，**陌生人实收现金总额 = ¥0**（无论小红书浏览量多少、加了多少好友、有多少人“说感兴趣”）。
- **董事会诊断**：说明当前「面向泛卖家卖 ¥19.9/¥399 合规情报订阅」存在**信任周期过长 + 付费意愿不足**的结构性错配，**立刻认赔停止，绝不补发更多免费试听或继续打磨 RuleRadar 看板**。
- **立刻切换的 3 个止损转向动作（Day 5–Day 7 执行）**：
  1. **砍掉信息订阅获客**：停止撰写/发布 RuleRadar 合规日报类小红书笔记，停止免费帮人配试听群。
  2. **All-in “零信任门槛”现成外包快单**：把全部日均 25 分钟精力集中到 **闲鱼搜素成交 + 开发者/跨境接单群（V2EX/电鸭/外贸实操群）**，只卖两款 **今天就能收钱的确定性交付物**：
     - **产品 A（¥299–¥599 一口价）**：跨境财务/ERP 表格自动对账清洗脚本、竞品价格/库存爬虫告警（先拿脱敏样本数据用 Ultra 20x 跑出 Demo 录屏，确认能跑再收款）；
     - **产品 B（¥99–¥199/条）**：利用 Google AI Ultra 自带的 **Google Flow**，直接在闲鱼接「独立站/亚马逊英文产品展示短视频 + 英文配音素材」急单（零额外算力成本，15 分钟出片）。
  3. **复用既有资产作“敲门砖”**：不再推销 RuleRadar，而是把 `calculator.html` 当作外包接单的**能力作品集**发给金主：“这类跨境核算工具我 24 小时内就能按你们表结构定制一套。”

### 2. 第 14 天终极财务止损线（2026-12-25）
- **触发条件**：若至第 14 天结束（距月度扣费前约 16 天），累计真实现金回款仍 **< ¥725**（未收回 50% 成本）且无已付定金的待交付订单。
- **强制动作**：**立即关闭 Google AI Ultra 20x 的下月自动续费**，下个计费周期降级回 \$20/月 Pro 或免费档，把损失严格锁死在首月单期以内，不让沉没成本拖垮次月现金流。
