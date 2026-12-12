# RuleRadar 24 小时试运行稳定性巡检日志

| 时间 | 周期标签 | 官方源连通 | 平均延迟 | 新捕获更新 | 公开外包线索(命中/总) | Pytest | 媒体与网页资产 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 2026-12-12 00:40:23 CST | Cycle-0-Launch | 9/9 | 2106 ms | 0 条 | 15/15 | ✅ PASS (8 passed in 0.05s) | ✅ 完整 |
| 2026-12-12 00:52:09 CST | Autopilot-Baseline | 9/9 | 1194 ms | 0 条 | 10/13 | ✅ PASS (9 passed in 0.05s) | ✅ 完整 |
| 2026-12-12 01:00:57 CST | Turbo-Baseline | 9/9 | 1138 ms | 4 条 | 4/8 | ✅ PASS (10 passed in 0.06s) | ✅ 技术完整 / ⚠️ 商业缺 真实微信号,dist/qr-pay.png |
| 2026-12-12 01:17:54 CST | Refactor-Verify | 9/9 | 1522 ms | 8 条 | 0 条 | ⚠️ 缺 真实微信号,dist/qr-pay.png,GEMINI_API_KEY |
| 2026-12-12 01:51:57 CST | Live-Gemini-Verify | 9/9 | 3837 ms | 0 条 | 0 条 | ⚠️ 缺 真实微信号,dist/qr-pay.png |
| 2026-12-12 08:07:17 CST | QR-Asset-Verify | 9/9 | 941 ms | 0 条 | 0 条 | ⚠️ 缺 真实微信号 |
| 2026-12-12 08:11:26 CST | Commercial-Ready-Verify | 9/9 | 971 ms | 0 条 | 0 条 | ✅ 就绪 |
