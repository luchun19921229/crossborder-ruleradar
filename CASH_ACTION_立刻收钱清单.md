# Google AI Ultra 20x · 48 小时立刻收钱行动清单

> **诚实边界先讲清楚**：AI 不能直接印钱、无法把 Google 送的 \$100 云计算抵扣金直接提现到银行卡，更不能拿你的账号去违法倒卖 Key（会导致 \$200 账号被封）。**真正能直接转进你微信/支付宝的现金，靠的是下面 4 步可立刻交付的真产品与真服务。**

---

## 动作 1：今天就能到账 ¥160–¥200（零开发、找熟人拼家庭组）
你的 Google AI Ultra 附带 **30 TB Google One 云盘** + **YouTube Premium 家庭版**，最多可拉 **5 位家庭成员**。
- **操作入口**：打开 [families.google.com](https://families.google.com) 建立家庭组。
- **安全红线**：**只找现实中认识的亲友/同事**（不要在闲鱼/贴吧公开拼陌生人，防 Google 风控连坐封号）。
- **直接复制发朋友圈/微信的拼车话术**：
  > 「我开了最高档的 Google AI Ultra 家庭组，里面带了 **YouTube Premium 免广告（全平台+YT Music）** 和人均几 TB 的 **Google Drive 云盘**，还剩 4 个坑位只拉熟人，**¥45/月（或 ¥120/季度）**，有需要看油管/备份照片的朋友直接微信我拉你。」
- **结果**：拉满 4 人，今天立刻现金回血 **¥160–¥180/月**。

---

## 动作 2：今晚锁死 $100/月官方云与 API 赠金（以后跑任务不花额外现金）
1. 登录 [developers.google.com/program](https://developers.google.com/program)（用充值了 Ultra 的同一 Google 账号），确认激活 **Google Developer Program Premium** 并把 **\$100/月 GCP/GenAI 抵扣金** 绑定到结算账号。
2. 登录 [aistudio.google.com/apikey](https://aistudio.google.com/apikey)，选择绑定了上述 \$100 赠金的 Project 生成 `GEMINI_API_KEY`。
3. 在项目目录把 `.env.example` 复制为 `.env` 并填入 `GEMINI_API_KEY`，运行验证命令：
   ```bash
   cd /Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar
   uv run ruleradar check-ultra
   ```

---

## 动作 3：最快 24 小时收到陌生人转账（闲鱼双链接 + 小红书引流）
本项目已经替你做好了**全套封面图 + 可直接复制的闲鱼/小红书上架文案**：
1. **放入你的真实收款码与微信号**：
   - 把你的微信/支付宝收款码截图存为：`dist/qr-pay.png`（网页弹窗会自动显示出来）。
   - 打开 `config.json` 把 `contact_wechat` 改成你的微信号，运行 `uv run ruleradar build-site`。
2. **用浏览器打开老板专用工作台（本地离线文件，绝不推公网）**：
   - 直接双击打开：`owner/promo-cards.html`（若想要团队今天刚写好的 3 篇完整小红书图文与 72 小时私域成交脚本，直接查看 `team_outputs/sprint-01/`）
   - 左侧有 4 张按 3:4 比例排好版的封面（Mac 按 `Cmd + Shift + 4` 框选截图即可），右侧点**「一键复制文案」**直接上架：
     - **链接 A（走量破冰 ¥19.9）**：跨境独立站 9 大平台规则变动每日推送（30天体验卡）——收到钱后只需把客户的飞书/企微群 Webhook 录入系统即可自动发货！
     - **链接 B（高客单极速定制 ¥299 起）**：跨境电商/外贸 Python 自动化脚本、竞品监控、毛利/对账网页小工具定制——**这是压榨你 20x 算力的王牌变现方式**：接到需求后直接丢回 Antigravity，让我在 15 分钟内帮你写出代码+自测+出演示录屏，你验收交货收款！
     - **顺手接 Google Flow 视频素材单**：如果卖家需要独立站英文产品展示短视频/配音，直接用你 Ultra 自带的 **Google Flow** 顶配额度生成，按条收 ¥99–¥199，零额外成本。
3. **用计算器页当免费钩子引流**：
   - 同步把 `dist/calculator.html`（独立站毛利&拒付生死线计算器）和 `dist/index.html`（9 大平台合规看板）推到 GitHub Pages（运行 `./scripts/deploy_github.sh --public`），把链接发给小红书/社群咨询的卖家，网页底部的付费转化按钮会直接引导加你微信/扫码转账。

---

## 动作 4：收款记账与全自动履约（一条命令搞定）
每收到一笔微信/支付宝转账（无论是亲友分摊、¥19.9 体验卡、¥299 定制单还是 ¥1,299 服务商白标年费），运行一次记录命令：

```bash
# 示例 1：收到 1 位亲友/定制单转账 ¥180
uv run ruleradar add-client --name "家庭组分摊-张三" --plan custom_gig --paid 180 --days 30 --channel none

# 示例 2：收到 1 个卖家 ¥19.9 30天体验群推送
uv run ruleradar add-client --name "某独立站卖家" --plan trial_19_9 --paid 19.9 --days 30 --channel wecom --webhook "客户企微机器人URL"

# 示例 3：收到 1 家代运营 ¥1,299 年费白标
uv run ruleradar add-client --name "某Shopify服务商" --plan agency_1299 --paid 1299 --days 365 --channel feishu --webhook "客户飞书机器人URL"

# 随时查看距离 ¥1,450/月 Ultra 成本回血还差多少
uv run ruleradar revenue
```
*(若使用 GitHub Actions 云端定时推群，把 `data/clients.json` 的内容复制粘贴到 GitHub 仓库 Secret `CLIENTS_JSON` 里，即可关机自动给所有付费客户群准点推送！)*
