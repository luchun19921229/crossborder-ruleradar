# RuleRadar 出海合规哨兵 · 回血 & 挣钱作战手册

> **核心策略**：用你已购买的 Google AI Ultra 20x 自带的 **$100/月开发者赠金** + **GitHub Actions 免费云端定时**，跑起这套 B2B 合规预警微 SaaS，零现金服务器成本。**谈成 1 家代运营白标客户（¥1,299/年）或 4 个卖家年付（¥399/年）即可完成首月回血，之后纯利滚雪球。**

---

## 第一步：今晚 5 分钟领回 $100/月 确定性硬福利（立即止血）

1. **激活 Google Developer Program Premium 权益**：
   - 登录 [developers.google.com/program](https://developers.google.com/program)（使用你购买 Google AI Ultra 的同一 Google 账号）。
   - 确认账号已显示 **Google Developer Program Premium / Ultra** 身份，按页面引导领取每月 **$100 USD Google Cloud / GenAI 开发者抵扣金** 绑定到你的 GCP Billing 结算账号。
2. **创建 0 现金扣费的 Gemini API Key**：
   - 打开 [aistudio.google.com/apikey](https://aistudio.google.com/apikey)，选择绑定了上述 $100 赠金结算账号的 Google Cloud Project，生成一个 API Key。
   - 复制项目根目录 `.env.example` 为 `.env`，填入 `GEMINI_API_KEY=...`（默认模型已配置为最新的 `gemini-4-hydrogen`）。
3. **家庭组熟人分摊回血（每月再稳回 ¥140–¥200）**：
   - 在 [families.google.com](https://families.google.com) 把 **30 TB Google One 云盘** 与 **YouTube Premium 家庭版** 分享给 **现实中认识的 3–5 位亲友/同事**（切勿公开挂闲鱼拼陌生人以防连坐风控），每人每月分摊 ¥40–¥50。

---

## 第二步：1 分钟上云，实现白天上班、电脑关机 0 介入自动跑活

项目内已配好 `.github/workflows/daily_radar.yml`（每天北京时间 **17:30** 自动抓取 9 大官方源 → Gemini 结构化中文翻译 → 推送飞书/企微群 → 自动更新并部署 GitHub Pages 在线看板）。

在项目目录执行：
```bash
chmod +x scripts/deploy_github.sh
./scripts/deploy_github.sh --public
```
随后按脚本提示执行：
```bash
gh secret set GEMINI_API_KEY
# 接到客户订单后，把客户的群机器人 Webhook 填进来
gh secret set FEISHU_WEBHOOK_URL
gh secret set WECOM_WEBHOOK_URL
```
最后到 GitHub 仓库的 **Settings → Pages → Source** 选择 **`GitHub Actions`**，即可获得一个 24 小时在线、带交互筛选和付费订阅入口的 SaaS 网址。

*(记得先打开 `config.json`，把 `contact_wechat` 改成你自己的微信号，再运行 `uv run ruleradar build-site` 重新生成页面！)*

---

## 第三步：明天就能发出去收钱的 3 套获客话术（含今晚真实抓到的规则钩子）

### 话术 1：小红书 / 知乎 / 独立站论坛图文帖（引流卖 ¥399/年个人卖家版）
> **标题**：做独立站最怕半夜接口挂掉！刚截获本周 3 条必查官方变更（附验证清单）
>
> **正文**：
> 很多做 Shopify / WooCommerce / Stripe 的团队，平常根本没空天天刷英文开发者 Changelog，结果一不小心就踩雷。刚刚用自动化哨兵巡检完 12 月最新官方源，这 3 条务必让技术/财务今晚过一遍：
> 1. 🔴 **WooCommerce 紧急安全补丁（12-10 发布）**：9.8.7–11.3.1 全系受影响，官方要求立即升级到 `11.3.2`；另外 `11.4/11.5` 改了结账区块 Hook 时序，别盲目开自动大版本更新。
> 2. 🔴 **Shopify 订单新增「部分余额豁免」（12-09 上线）**：部分减免后订单状态**不会**自动变 Paid，金额写入 write-off 核销报表，自研 ERP 如果只按总额对账必出差异！
> 3. 🟡 **Stripe 年底（12-31 前）加速上线后量子加密 PQC**：老旧 OpenSSL 服务器或限制包大小的防火墙/WAF 务必提前拨测，防年底收单抖动。
>
> 我把 6 个跨境官方一手源（Shopify / Stripe / WooCommerce / Amazon SP-API）做成了一个每日 17:30 自动更新的中文合规看板 + 企微/飞书告警，**不用碰你店铺任何账号密码**。评论区扣「清单」，发你今日完整版（带官方原文链接+三步排查步骤）免费看 3 天！

### 话术 2：1v1 私信 Shopify/Woo 建站代运营 & 跨境 ERP 老板（卖 ¥1,299/年白标群机器人，1 单回血！）
> 「X 总打扰，我看你们团队帮不少出海卖家维护 Shopify / WooCommerce 独立站。最近两天刚连着出了两件很容易坑到客户的官方变动：一个是 **WooCommerce 9.8.7–11.3.1 的安全漏洞（12-10 刚出 11.3.2 补丁）**，另一个是 **Shopify 订单部分减免（Waive balance）导致 ERP 对账状态不变的坑**。
>
> 我这边搭了个全自动「出海合规哨兵」，每天下午 5 点半自动扫 6 个官方一手英文更新，翻译成「受影响角色 / 截止时间 / 三步排查清单」，**直接推到你们技术或客户的飞书/企微群里**，还能一键导出白标客户周报（等于帮你们多了一项高价值运维服务，不用自己养人天天盯英文文档）。
>
> **前 3 天免费往你们测试群里推**，你觉得每天内容确实准、能帮团队省排查时间，按 **¥1,299/年** 开个企业群版；不合适随时撤机器人，零成本。发我个测试群 Webhook 就能试跑？」

### 话术 3：跨境卖家/财务微信群福利切入（低门槛转化）
> 「整理了一份今天 12 月最新的《Shopify / Stripe / WooCommerce 平台规则变更排查清单》（包含刚刚发布的 Woo 11.3.2 安全必升版本、Shopify 订单部分核销对账坑、Stripe 12 月底 PQC 加密升级检查项），每条都附了官方原文链接和 3 步自查动作，需要的老板我直接发文件，每天傍晚群里也会顺手同步高危红线提醒。」

---

## 第四步：日常 0 介入 + 15 分钟收钱节奏（每天循环）
- **白天（09:30–17:30）**：你在公司正常上班，GitHub Actions 在海外云端自动拉取 6 个官方源 → 调你的 $100 赠金 Gemini API 翻成中文卡片 → 推到你自己的飞书/企微验收群。
- **下班后（20:00–20:20）**：你花 15 分钟在手机上扫一眼 `dist/daily-digest.md` 和官方链接确认无误，有高危更新（如今天这种安全补丁）就顺手转给潜客或发一条朋友圈/小红书，直接收款。
- **回血完成信号**：收到 **1 个 ¥1,299 白标年费** 或 **4 个 ¥399 年费**，你的首月工具成本彻底清零，随后每多接一个群都是接近 100% 毛利的纯利润（可继续扩充监控源：TikTok Shop、Meta Marketing API、EU VAT/GPSR 法规源）。
