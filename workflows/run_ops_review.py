"""Zero-spin, QA-gated operations review workflow (runs LLM only when telemetry fingerprint changes)."""

from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parent.parent
UV_BIN = shutil.which("uv") or "uv"
REFL_DIR = ROOT / "reflections"
REVIEWS_DIR = REFL_DIR / "reviews"
REJECTED_DIR = REFL_DIR / "rejected_drafts"
LAST_STATE_FILE = REFL_DIR / "last_review_state.json"


def _load_autopilot_helpers():
    spec = importlib.util.spec_from_file_location("autopilot_tick", ROOT / "scripts" / "autopilot_tick.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["autopilot_tick"] = mod
    spec.loader.exec_module(mod)
    return mod


def _read_persona(rel_path: str) -> str:
    return (ROOT / "vendor" / "agency-agents-zh" / rel_path).read_text(encoding="utf-8")


async def _run_ops_review() -> None:
    subprocess.run(
        [UV_BIN, "run", "python", "scripts/autopilot_tick.py", "--label", "Ops-Review"],
        cwd=str(ROOT),
        check=True,
    )

    telemetry = json.loads((REFL_DIR / "latest_telemetry.json").read_text(encoding="utf-8"))
    fp = telemetry["state_fingerprint"]
    force = bool(isinstance(args, dict) and args.get("force"))

    prev_fp = ""
    if LAST_STATE_FILE.exists():
        prev_fp = json.loads(LAST_STATE_FILE.read_text(encoding="utf-8")).get("state_fingerprint", "")

    if not force and fp == prev_fp:
        log(f"State fingerprint {fp} unchanged; skipping LLM review to save tokens.")
        print(f"SKIP: state unchanged ({fp})")
        return

    now_obj = datetime.now(timezone.utc).astimezone()
    now_str = now_obj.strftime("%Y-%m-%d %H:%M %Z")
    stamp = now_obj.strftime("%Y-%m-%d-%H%M")

    cfo_persona = _read_persona("company/chief-financial-officer.md")
    qa_persona = _read_persona("testing/testing-reality-checker.md")
    leads_txt = (ROOT / "trial_run_24h" / "LIVE_GIG_LEADS.md").read_text(encoding="utf-8")[:2500]
    backlog_txt = (REFL_DIR / "NEXT_ITERATION_BACKLOG.json").read_text(encoding="utf-8")

    phase("Phase 1: 简明运营与财务简报")
    brief_prompt = f"""你是团队 CFO 与运营负责人。请用 **不超过 600 字** 的简洁中文做一次务实复盘（禁止空话套话）：
{cfo_persona[:2000]}

---
当前遥测 ({now_str}):
```json
{json.dumps(telemetry, ensure_ascii=False, indent=2)}
```

最新 V2EX 外包雷达:
{leads_txt}

待办积压:
```json
{backlog_txt}
```

请严格基于上面真实数据输出：
1. 本次变化点与本月真实回血进度；
2. 当前阻塞收款的真实卡点（未配置 Key / 微信 / 收款码时必须直说）；
3. 最多 1 条本地可执行代码改进建议（如无需改动则写「无需代码改动」）。
"""
    brief_md = await agent(brief_prompt, schema={"type": "string"}, role="CFO 简报", model="inherit")

    phase("Phase 2: Reality Checker 强制阻断闸门")
    qa_schema = {
        "type": "object",
        "properties": {
            "approved": {"type": "boolean"},
            "issues": {"type": "array", "items": {"type": "string"}},
            "summary": {"type": "string"},
            "new_lessons": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["approved", "issues", "summary", "new_lessons"],
    }
    qa_prompt = f"""你是 Reality Checker（严格阻断官）。
{qa_persona[:2000]}

---
真实遥测:
```json
{json.dumps(telemetry, ensure_ascii=False, indent=2)}
```

待审简报:
{brief_md}

核查规则：
- 若简报夸大收入（如 total_paid_cny=0 却暗示即将回本）、捏造数据、泄露敏感路径或建议了违规操作，`approved` 必须为 `false`；
- 只有事实准确、克制务实才返回 `approved: true`。
"""
    qa_res = await agent(qa_prompt, schema=qa_schema, role="现实核查闸门", model="inherit")

    if not qa_res.get("approved"):
        REJECTED_DIR.mkdir(parents=True, exist_ok=True)
        rej_file = REJECTED_DIR / f"{stamp}-rejected.md"
        rej_file.write_text(
            f"# QA 拦截草稿 ({now_str})\n\n原因: {qa_res.get('issues')}\n\n---\n\n{brief_md}\n",
            encoding="utf-8",
        )
        raise RuntimeError(f"Reality Checker rejected draft ({qa_res.get('issues')}); saved to {rej_file}")

    REVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    rev_file = REVIEWS_DIR / f"{stamp}.md"
    rev_file.write_text(
        f"# 运营简报 ({now_str} · fp={fp})\n\n> QA: ✅ {qa_res.get('summary')}\n\n{brief_md.strip()}\n",
        encoding="utf-8",
    )

    helper = _load_autopilot_helpers()
    added = helper.append_unique_lessons(REFL_DIR / "MEMORY_LESSONS.md", qa_res.get("new_lessons", []), now_obj.strftime("%Y-%m-%d"))
    LAST_STATE_FILE.write_text(
        json.dumps({"state_fingerprint": fp, "reviewed_at": now_str, "review_file": str(rev_file.relative_to(ROOT))}, indent=2) + "\n",
        encoding="utf-8",
    )
    changelog = REFL_DIR / "ITERATION_CHANGELOG.md"
    prev_cl = changelog.read_text(encoding="utf-8") if changelog.exists() else "# 迭代变更日志\n"
    changelog.write_text(
        prev_cl.rstrip() + f"\n- **{now_str}**：状态变更 (`fp={fp}`) 完成简报与 QA 验收 -> `{rev_file.relative_to(ROOT)}` (+{added} lessons)。\n",
        encoding="utf-8",
    )
    print(f"Approved review saved -> {rev_file}")


await _run_ops_review()
