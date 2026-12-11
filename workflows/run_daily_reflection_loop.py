"""Perpetual Daily PDCA Self-Reflection & Safe Iteration Workflow."""

from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path("/Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar")
VENDOR = ROOT / "vendor" / "agency-agents-zh"
REFL_DIR = ROOT / "reflections"
DAILY_DIR = REFL_DIR / "daily"
DAILY_DIR.mkdir(parents=True, exist_ok=True)


def _load_evolution_engine():
    spec = importlib.util.spec_from_file_location(
        "evolution_engine", ROOT / "scripts" / "evolution_engine.py"
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["evolution_engine"] = mod
    spec.loader.exec_module(mod)
    return mod


def read_persona(rel_path: str) -> str:
    return (VENDOR / rel_path).read_text(encoding="utf-8")


subprocess.run(
    ["/Users/mr.lcccc/.local/bin/uv", "run", "python", "scripts/evolution_engine.py"],
    cwd=str(ROOT),
    check=True,
)
evo = _load_evolution_engine()
telemetry = json.loads((REFL_DIR / "latest_telemetry.json").read_text(encoding="utf-8"))
today_str = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d")
now_str = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M %Z")

memory_txt = (REFL_DIR / "MEMORY_LESSONS.md").read_text(encoding="utf-8")
backlog_txt = (REFL_DIR / "NEXT_ITERATION_BACKLOG.json").read_text(encoding="utf-8")
stability_txt = (ROOT / "trial_run_24h" / "STABILITY_LOG.md").read_text(encoding="utf-8") if (ROOT / "trial_run_24h" / "STABILITY_LOG.md").exists() else "无"
leads_txt = (ROOT / "trial_run_24h" / "LIVE_GIG_LEADS.md").read_text(encoding="utf-8")[:3500] if (ROOT / "trial_run_24h" / "LIVE_GIG_LEADS.md").exists() else "无"

CTX = (
    f"## 当日闭环遥测数据 ({now_str})\n"
    f"```json\n{json.dumps(telemetry, ensure_ascii=False, indent=2)}\n```\n\n"
    f"### 长期进化经验库 (MEMORY_LESSONS.md)\n{memory_txt}\n\n"
    f"### 当前待迭代积压 (NEXT_ITERATION_BACKLOG.json)\n```json\n{backlog_txt}\n```\n\n"
    f"### 稳定性巡检记录 (STABILITY_LOG.md)\n{stability_txt}\n\n"
    f"### 最新过滤后公开外包线索 (LIVE_GIG_LEADS.md 节选)\n{leads_txt}\n"
)

phase("Phase 1: 现实核查与增长猎单双线反思")

qa_persona = read_persona("testing/testing-reality-checker.md")
growth_persona = (
    read_persona("sales/sales-outbound-strategist.md")
    + "\n\n---\n\n"
    + read_persona("marketing/marketing-cross-border-ecommerce.md")
)

qa_prompt = f"""你是团队的【现实核查官 (Reality Checker)】。

{qa_persona}

---

{CTX}

请做冷酷的每日健康度与问题反思（Markdown 中文）：
1. 对比 `readiness` 状态与 `revenue` 实收现金，指出当前阻止系统自动闭环或现金回血的最大瓶颈；
2. 检查 `STABILITY_LOG.md` 与线索过滤质量，是否存在新的假信号、重复工作或退化风险；
3. 给出 1-2 条必须写入长期记忆的教训，以及 1 个 AI 可以在本地安全完成、通过 pytest 验证的改进建议。
"""

growth_prompt = f"""你是团队的【猎单与跨境增长官】。

{growth_persona}

---

{CTX}

请基于今天抓到的 `LIVE_GIG_LEADS.md` 与最新跨境动态做增长复盘（Markdown 中文）：
1. 分析当前公开线索的质量与命中率，说明为什么高价值单较多或较少；
2. 提出 1 条能立即优化 `scout_live_gigs.py` 或 `owner/gig-factory-kit.html` 获客转化率的具体小改动；
3. 给明天准备 1 个最锋利的出击切入点。
"""

qa_audit, growth_audit = await parallel(
    [
        ("现实核查官反思", qa_prompt),
        ("增长猎单官反思", growth_prompt),
    ],
    lambda item: agent(item[1], schema={"type": "string"}, role=item[0], model="inherit"),
)

phase("Phase 2: CEO+CFO+COO PDCA 董事会总结与进化积压更新")

board_persona = (
    read_persona("company/chief-executive-officer.md")
    + "\n\n---\n\n"
    + read_persona("company/chief-financial-officer.md")
    + "\n\n---\n\n"
    + read_persona("company/chief-operating-officer.md")
)

board_schema = {
    "type": "object",
    "properties": {
        "reflection_markdown": {"type": "string"},
        "new_lessons": {
            "type": "array",
            "items": {"type": "string"},
        },
        "backlog_items": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "title": {"type": "string"},
                    "risk_level": {"type": "string", "enum": ["safe_local", "needs_human"]},
                    "rationale": {"type": "string"},
                },
                "required": ["id", "title", "risk_level", "rationale"],
            },
        },
    },
    "required": ["reflection_markdown", "new_lessons", "backlog_items"],
}

board_prompt = f"""你们是【CEO + CFO + COO PDCA 联合反思董事会】。

{board_persona}

---

{CTX}

### 现实核查官今日反思
{qa_audit[:3000]}

### 增长猎单官今日反思
{growth_audit[:3000]}

---

请严格按照 JSON Schema 输出结构化反思决议：
1. `reflection_markdown`: 完整的中文每日 PDCA 反思报告（含：今日真实成果 / 深刻问题反思 / 根因剖析 / 明日安全自迭代动作与人类待办边界）；
2. `new_lessons`: 提炼 1–2 条极具含金量、不与已有 `MEMORY_LESSONS.md` 重复的长期经验教训；
3. `backlog_items`: 提出 1–2 条具体的下一步迭代任务（严格区分 `safe_local`（仅限本地代码/过滤/文案优化且可被 pytest 验收）与 `needs_human`（需老板本人账号/密钥/收款操作））。
"""

board_res = await agent(
    board_prompt,
    schema=board_schema,
    role="CEO+CFO+COO 反思董事会",
    model="inherit",
)

daily_file = DAILY_DIR / f"{today_str}-reflection.md"
daily_file.write_text(board_res["reflection_markdown"].strip() + "\n", encoding="utf-8")

lessons_added = evo.append_unique_lessons(
    REFL_DIR / "MEMORY_LESSONS.md",
    board_res.get("new_lessons", []),
    today_str,
)
backlog_added = evo.merge_backlog(
    REFL_DIR / "NEXT_ITERATION_BACKLOG.json",
    board_res.get("backlog_items", []),
    today_str,
)

changelog_path = REFL_DIR / "ITERATION_CHANGELOG.md"
prev_log = changelog_path.read_text(encoding="utf-8")
changelog_path.write_text(
    prev_log.rstrip()
    + f"\n- **{now_str}**：完成每日多智能体 PDCA 反思（写入 `reflections/daily/{today_str}-reflection.md`，新增长期经验 **{lessons_added}** 条，新增迭代任务 **{backlog_added}** 项）。\n",
    encoding="utf-8",
)

log(f"Saved {daily_file} | lessons_added={lessons_added} | backlog_added={backlog_added}")
print(f"Reflection Loop completed: {daily_file} (+{lessons_added} lessons, +{backlog_added} backlog)")
