"""3x/Day Commercial Asset Factory Workflow (Ultra 20x High-Frequency Production)."""

from datetime import datetime, timezone
from pathlib import Path


ROOT = Path("/Users/mr.lcccc/.gemini/antigravity/scratch/crossborder-ruleradar")
VENDOR = ROOT / "vendor" / "agency-agents-zh"
TODAY = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d")
HOUR = datetime.now(timezone.utc).astimezone().hour
OUT_DIR = ROOT / "factory_outputs" / TODAY
OUT_DIR.mkdir(parents=True, exist_ok=True)


def read_persona(rel_path: str) -> str:
    return (VENDOR / rel_path).read_text(encoding="utf-8")


requested_slot = (args.get("slot") if isinstance(args, dict) else None) or "auto"
if requested_slot == "auto":
    if HOUR < 13:
        slot = "morning"
    elif HOUR < 19:
        slot = "afternoon"
    else:
        slot = "evening"
else:
    slot = str(requested_slot)

digest_excerpt = (ROOT / "dist" / "daily-digest.md").read_text(encoding="utf-8")[:3200] if (ROOT / "dist" / "daily-digest.md").exists() else ""
leads_excerpt = (ROOT / "trial_run_24h" / "LIVE_GIG_LEADS.md").read_text(encoding="utf-8")[:3200] if (ROOT / "trial_run_24h" / "LIVE_GIG_LEADS.md").exists() else ""
lessons_txt = (ROOT / "reflections" / "MEMORY_LESSONS.md").read_text(encoding="utf-8")[:2000]

CTX = (
    f"## 商业弹药生产工厂上下文 ({TODAY} | 班次: {slot})\n"
    f"### 长期经验防线\n{lessons_txt}\n\n"
    f"### 最新平台规则摘要\n{digest_excerpt}\n\n"
    f"### 最新公开外包线索\n{leads_excerpt}\n"
)

phase(f"Factory Production ({slot}): 3位专家并行生产可售商业资产")

xhs_persona = read_persona("marketing/marketing-xiaohongshu-operator.md")
proto_persona = read_persona("engineering/engineering-rapid-prototyper.md")
video_persona = read_persona("design/design-video-prompt-engineer.md")
image_persona = read_persona("design/design-image-prompt-engineer.md")
qa_persona = read_persona("testing/testing-reality-checker.md")

if slot == "morning":
    tasks = [
        (
            "早班小红书爆款弹药官",
            f"{xhs_persona}\n---\n{CTX}\n请基于今日真实规则动态与独立站痛点，生成 **2 篇全新不重复的小红书引流图文（含<=20字标题、首图大字、正文、合规评论钩子）**，严禁任何微信号/微信谐音/站外硬链等限流词。",
        ),
        (
            "早班闲鱼高周转货架优化师",
            f"{image_persona}\n---\n{CTX}\n请针对闲鱼『独立站透明抠图/场景图』『电商对账脚本』生成 **3 组全新长尾搜词标题 + 防白嫖首图卖点大字 + 午休 15 分钟截流首句**。",
        ),
    ]
elif slot == "afternoon":
    tasks = [
        (
            "午班 15 分钟接单母版架构师",
            f"{proto_persona}\n---\n{CTX}\n请基于今天市场需求，设计 **1 个新的 ¥299–¥599 高频小工具蓝图与 Python 骨架代码**（如：TikTok/Amazon 广告花费异常预警脚本 或 跨境多币种含税报价单 HTML 模板），包含输入字段、输出格式和 3 条 pytest 验证用例。",
        ),
        (
            "午班私域极速成交话术官",
            f"{xhs_persona}\n---\n{CTX}\n请写出针对『上午询单未成交卖家』的下午茶回访激活话术 3 套（带计算器/差异报告截图标注用法）和朋友圈实单展示模板。",
        ),
    ]
else:
    tasks = [
        (
            "晚班 Google Flow 视频垂直 SKU 总监",
            f"{video_persona}\n---\n{CTX}\n请针对高毛利跨境垂直品类（如：智能穿戴/美妆护肤/居家咖啡器具）设计 **2 套可直接复制改产品名的 Google Flow / Gemini Omni 1.2 Flash 英文带货短视频 Prompt + Gemini 3.8 TTS 配音口播词**（含防 CGI 物理瑕疵与负面词）。",
        ),
        (
            "晚班 Nano Banana 3 商拍视觉总监",
            f"{image_persona}\n---\n{CTX}\n请设计 **2 套可直接接单的 Nano Banana 3 4K/8K 商拍场景图 + 原生透明 PNG 抠图 + 分层 SVG 品牌图标包 Master Prompt**，标明报价（¥69–¥149）与 10 分钟交付步骤。",
        ),
    ]

prod_a, prod_b = await parallel(
    tasks,
    lambda item: agent(item[1], schema={"type": "string"}, role=item[0], model="inherit"),
)

qa_prompt = f"""你是【现实核查官 (Reality Checker)】。

{qa_persona}

---

请对刚才产出的两份 `{slot}` 班次商业弹药做上线前合规与真实性快检（不超过 500 字 Markdown）：
1. 核查是否误触小红书/闲鱼违禁导流词或虚假承诺；
2. 指出老板拿去发帖/接单前需要手填的 1-2 个具体字段。

#### 产出 A
{prod_a[:3000]}

#### 产出 B
{prod_b[:3000]}
"""

qa_note = await agent(qa_prompt, schema={"type": "string"}, role="现实核查官快检", model="inherit")

out_file = OUT_DIR / f"{slot}-pack.md"
pack_content = (
    f"# RuleRadar 商业弹药工厂产出 ({TODAY} · {slot} 班次)\n\n"
    f"## 一、现实核查官发布前快检结论\n\n{qa_note.strip()}\n\n---\n\n"
    f"## 二、{tasks[0][0]} 成品\n\n{prod_a.strip()}\n\n---\n\n"
    f"## 三、{tasks[1][0]} 成品\n\n{prod_b.strip()}\n"
)
out_file.write_text(pack_content, encoding="utf-8")

changelog_path = ROOT / "reflections" / "ITERATION_CHANGELOG.md"
prev = changelog_path.read_text(encoding="utf-8")
changelog_path.write_text(
    prev.rstrip() + f"\n- **{TODAY} ({slot} 工厂班次)**：产出可售商业弹药包 `factory_outputs/{TODAY}/{slot}-pack.md` ({out_file.stat().st_size} B)。\n",
    encoding="utf-8",
)

log(f"Factory generated {out_file} ({out_file.stat().st_size} bytes)")
print(f"Content Asset Factory ({slot}) completed -> {out_file}")
