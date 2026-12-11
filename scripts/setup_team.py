"""Install selected agency-agents-zh specialists into workspace .agents/skills/ and team_roster.json."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys

CORE_TEAM: list[tuple[str, str, str]] = [
    ("company/chief-executive-officer.md", "CEO 首席执行官", "战略拍板、聚焦高ROI变现路径、砍掉低价值支线"),
    ("company/chief-financial-officer.md", "CFO 首席财务官", "死盯 ¥1,450/月 Ultra 成本核算、定价阶梯与回血止损"),
    ("company/chief-operating-officer.md", "COO 首席运营官", "10天军令状日结调度与15分钟标准化交付流水线"),
    ("marketing/marketing-cross-border-ecommerce.md", "跨境电商运营专家", "提炼 Shopify/Stripe/PayPal 卖家与代运营真实痛点"),
    ("marketing/marketing-xiaohongshu-operator.md", "小红书运营专家", "撰写高点击爆款标题、3:4 图文脚本与评论区私信承接"),
    ("marketing/marketing-private-domain-operator.md", "私域运营专家", "设计微信朋友圈、5分钟欢迎语与试听转年付成交SOP"),
    ("sales/sales-offer-lead-gen-strategist.md", "高转化 Offer 与获客策略师", "打磨不可抗拒报价结构（¥19.9/¥299/¥599/¥1,299）与冷私信话术"),
    ("sales/sales-outbound-strategist.md", "精准拓客猎单官", "主动去闲鱼/V2EX/小红书需求池截流拿单，绝不干等"),
    ("design/design-video-prompt-engineer.md", "视频提示词工程师", "榨干 Google Flow / Omni 1.2 Flash 商拍短视频产能"),
    ("design/design-image-prompt-engineer.md", "图像提示词工程师", "榨干 Nano Banana 3 8K商拍/透明抠图/分层SVG产能"),
    ("engineering/engineering-rapid-prototyper.md", "快速原型工程师", "15-30分钟极速交付闲鱼 ¥299/¥599 定制单与网页小工具"),
    ("engineering/engineering-feishu-integration-developer.md", "飞书集成开发工程师", "负责飞书/企微群机器人卡片、Webhook 路由与多维表交付"),
    ("testing/testing-reality-checker.md", "现实核查官 (Reality Checker)", "无情证伪审计，消除自嗨并拦截未验证的交付缺陷"),
]


def parse_agent_markdown(text: str) -> tuple[dict[str, str], str]:
    """Parse YAML frontmatter keys (name, description, etc.) and markdown body."""
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, flags=re.DOTALL)
    if not match:
        return {}, text.strip()

    fm_raw, body = match.group(1), match.group(2).strip()
    meta: dict[str, str] = {}
    for line in fm_raw.splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k:
            meta[k] = v
    return meta, body


def install_agents(root: Path, agent_specs: list[tuple[str, str, str]]) -> list[dict[str, str]]:
    """Convert vendor/agency-agents-zh/*.md into .agents/skills/agency-*/SKILL.md."""
    vendor_dir = root / "vendor" / "agency-agents-zh"
    if not vendor_dir.exists():
        raise FileNotFoundError(
            f"Missing {vendor_dir}. Run: git clone --depth 1 https://github.com/jnMetaCode/agency-agents-zh.git vendor/agency-agents-zh"
        )

    skills_root = root / ".agents" / "skills"
    skills_root.mkdir(parents=True, exist_ok=True)

    roster: list[dict[str, str]] = []
    for rel_path, role_zh, mission in agent_specs:
        src_file = vendor_dir / rel_path
        if not src_file.exists():
            raise FileNotFoundError(f"Agent definition not found: {src_file}")

        raw_text = src_file.read_text(encoding="utf-8")
        meta, body = parse_agent_markdown(raw_text)
        stem = src_file.stem
        skill_name = f"agency-{stem}"
        department = Path(rel_path).parts[0]
        display_name = meta.get("name") or role_zh
        description = (meta.get("description") or f"{role_zh} — {mission}").replace('"', "'")

        skill_dir = skills_root / skill_name
        skill_dir.mkdir(parents=True, exist_ok=True)
        skill_file = skill_dir / "SKILL.md"

        skill_md = (
            f"---\n"
            f"name: {skill_name}\n"
            f'description: "{description}"\n'
            f"---\n\n"
            f"> 来源：`jnMetaCode/agency-agents-zh/{rel_path}` | 团队定位：**{role_zh}**（{mission}）\n\n"
            f"{body}\n"
        )
        skill_file.write_text(skill_md, encoding="utf-8")

        roster.append(
            {
                "skill_name": skill_name,
                "agent_name": display_name,
                "role_zh": role_zh,
                "department": department,
                "mission": mission,
                "source_path": f"vendor/agency-agents-zh/{rel_path}",
                "skill_path": f".agents/skills/{skill_name}/SKILL.md",
            }
        )

    return roster


def main(argv: list[str] | None = None) -> int:
    root = Path(__file__).resolve().parent.parent
    args = argv if argv is not None else sys.argv[1:]

    roster_path = root / "team_roster.json"
    existing_specs: list[tuple[str, str, str]] = list(CORE_TEAM)
    seen = {item[0] for item in existing_specs}

    for extra_rel in args:
        clean_rel = extra_rel.strip().lstrip("./")
        if clean_rel and clean_rel not in seen:
            stem = Path(clean_rel).stem
            existing_specs.append((clean_rel, stem, "按需增补的专业顾问角色"))
            seen.add(clean_rel)

    roster = install_agents(root, existing_specs)
    roster_path.write_text(
        json.dumps(roster, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"✅ Installed {len(roster)} AI team members into .agents/skills/ and updated team_roster.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
