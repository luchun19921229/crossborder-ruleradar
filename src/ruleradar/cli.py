"""CLI entrypoint for RuleRadar."""

from __future__ import annotations

import argparse
import json
import logging
import os
from pathlib import Path
import time

from ruleradar.analyzer import analyze_item
from ruleradar.clients import ClientRegistry
from ruleradar.env_utils import load_dotenv
from ruleradar.fetcher import fetch_all_sources
from ruleradar.models import AnalyzedItem
from ruleradar.notifier import dispatch_webhooks
from ruleradar.site_builder import build_static_site
from ruleradar.sources import DEFAULT_SOURCES
from ruleradar.storage import RadarStorage

logger = logging.getLogger(__name__)


def _load_config(config_path: Path) -> dict:
    if config_path.exists():
        return json.loads(config_path.read_text(encoding="utf-8"))
    return {}


def _print_revenue_ledger(registry: ClientRegistry) -> None:
    summary = registry.revenue_summary()
    print(f"=== Google AI Ultra (¥1,450/月) 现金回血账本 ({summary['billing_month']}) ===")
    print(f"本月真实收款 : ¥{summary['total_paid_cny']:.2f} ({summary['total_orders']} 单)")
    print(f"累计总收款   : ¥{summary['lifetime_paid_cny']:.2f} ({summary['lifetime_orders']} 单)")
    print(f"本月回血进度 : {summary['recovery_pct']}%")
    print(f"距离回本缺口 : ¥{summary['remaining_to_break_even_cny']:.2f}")
    print(f"有效活跃客户 : {summary['active_count']} 家")
    if summary["expiring_within_3d"]:
        print(f"3日内到期提醒: {', '.join(summary['expiring_within_3d'])}")
    if summary["remaining_to_break_even_cny"] == 0:
        print("🎉 已实现本月 Ultra 成本 100% 现金回本！之后每一笔都是纯利润！")


def cmd_sync(args: argparse.Namespace, root: Path) -> int:
    load_dotenv(root / ".env")
    storage = RadarStorage(
        db_path=root / "data" / "ruleradar.db",
        snapshot_path=root / "data" / "latest_items.json",
    )
    storage.seed_from_snapshot()
    existing_map = {item.item_id: item for item in storage.list_all_from_db()}

    raw_items = fetch_all_sources(DEFAULT_SOURCES, limit_per_source=args.limit_per_source)
    print(f"Fetched {len(raw_items)} live items from {len(DEFAULT_SOURCES)} sources.")

    has_key = bool(os.getenv("GEMINI_API_KEY", "").strip())
    require_llm = bool(args.require_llm or args.notify)
    if require_llm and not has_key:
        logger.error("GEMINI_API_KEY is required when --require-llm or --notify is set.")
        return 1

    newly_analyzed: list[AnalyzedItem] = []
    failed_count = 0
    for raw in raw_items:
        existing = existing_map.get(raw.item_id)
        needs_upgrade = bool(has_key and existing and existing.analyzer_mode == "heuristic")
        if not args.force and existing is not None and not needs_upgrade:
            continue
        try:
            analyzed = analyze_item(raw, require_llm=require_llm)
        except Exception as exc:
            failed_count += 1
            logger.error("Skipping %s because LLM analysis failed: %s", raw.item_id, exc)
            continue
        newly_analyzed.append(analyzed)
        if analyzed.analyzer_mode == "gemini" and len(raw_items) > 1:
            time.sleep(0.8)

    if newly_analyzed:
        storage.upsert_items(newly_analyzed)
    all_items = storage.load_snapshot()
    config = _load_config(root / "config.json")
    registry = ClientRegistry(root / "data" / "clients.json")
    rev_summary = registry.revenue_summary()
    out_html = build_static_site(all_items, config=config, dist_dir=root / "dist", revenue_summary=rev_summary)
    print(f"Processed {len(newly_analyzed)} new/updated items (skipped/failed: {failed_count}). Total stored: {len(all_items)}.")
    print(f"Built static site: {out_html}")

    if args.notify:
        notify_items = all_items if args.notify_all else newly_analyzed
        if not notify_items:
            print("No new compliance items to notify; skipping webhook dispatch.")
        else:
            active_clients = registry.active_webhook_clients()
            results = dispatch_webhooks(notify_items, clients=active_clients, allow_heuristic=False)
            print(f"Webhook dispatch results ({len(active_clients)} paid clients): {results}")
    return 0


def cmd_build_site(args: argparse.Namespace, root: Path) -> int:
    storage = RadarStorage(
        db_path=root / "data" / "ruleradar.db",
        snapshot_path=root / "data" / "latest_items.json",
    )
    storage.seed_from_snapshot()
    items = storage.load_snapshot()
    config = _load_config(root / "config.json")
    registry = ClientRegistry(root / "data" / "clients.json")
    rev_summary = registry.revenue_summary()
    out_html = build_static_site(items, config=config, dist_dir=root / "dist", revenue_summary=rev_summary)
    print(f"Rebuilt site, calculator & promo studio with {len(items)} items -> {out_html}")
    return 0


def cmd_add_client(args: argparse.Namespace, root: Path) -> int:
    registry = ClientRegistry(root / "data" / "clients.json")
    platforms = [p.strip() for p in args.platforms.split(",") if p.strip()] if args.platforms else []
    record = registry.add_client(
        name=args.name,
        plan=args.plan,
        amount_paid_cny=args.paid,
        days=args.days,
        channel=args.channel,
        webhook_url=args.webhook,
        platforms=platforms,
        min_severity=args.min_severity,
    )
    print(f"✅ 已入账客户: {record.name} | 套餐: {record.plan} | 实收: ¥{record.amount_paid_cny:.2f} | 到期: {record.expires_at}")
    _print_revenue_ledger(registry)
    return 0


def cmd_revenue(args: argparse.Namespace, root: Path) -> int:
    registry = ClientRegistry(root / "data" / "clients.json")
    _print_revenue_ledger(registry)
    return 0


def cmd_check_ultra(args: argparse.Namespace, root: Path) -> int:
    load_dotenv(root / ".env")
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("⚠️  当前未检测到 GEMINI_API_KEY（请确保从 Ultra 自带的 $100/月开发者赠金项目生成，0 现金扣费）：")
        print("  1. 登录 https://developers.google.com/program 确认 Google Developer Program Premium 已激活并领取 $100 GCP/GenAI 抵扣金。")
        print("  2. 登录 https://aistudio.google.com/apikey 选择绑定了上述赠金结算账号的 Project 创建 API Key。")
        print("  3. 复制 .env.example 为 .env 并填入 GEMINI_API_KEY=你的Key，再重新运行 `uv run ruleradar check-ultra` 验证。")
        return 0

    try:
        from google import genai

        primary = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip() or "gemini-3.8-flash"
        candidates = list(dict.fromkeys([primary, "gemini-3.5-flash", "gemini-2.5-flash"]))
        client = genai.Client(api_key=api_key)
        interactions_api = (
            client.interactions.with_options(max_retries=0)
            if hasattr(client.interactions, "with_options")
            else client.interactions
        )
        last_exc: Exception | None = None
        for candidate in candidates:
            try:
                interaction = interactions_api.create(
                    model=candidate,
                    input="Reply OK",
                    store=False,
                    timeout=25.0,
                )
                print(f"✅ Ultra Developer API 连通成功！模型: {candidate} | 响应: {(interaction.output_text or '').strip()}")
                return 0
            except Exception as exc:
                last_exc = exc
        raise last_exc or RuntimeError("No responsive Gemini model")
    except Exception as exc:
        print(f"❌ GEMINI_API_KEY 检测失败: {exc}")
        return 1


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(prog="ruleradar", description="RuleRadar 出海合规哨兵 CLI")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Project root directory")

    sub = parser.add_subparsers(dest="command", required=True)
    p_sync = sub.add_parser("sync", help="Fetch live feeds, analyze, update DB/snapshot, and build site")
    p_sync.add_argument("--limit-per-source", type=int, default=4)
    p_sync.add_argument("--force", action="store_true", help="Re-analyze existing items")
    p_sync.add_argument("--require-llm", action="store_true", help="Refuse heuristic fallback if Gemini fails or key is missing")
    p_sync.add_argument("--notify", action="store_true", help="Send configured Feishu/WeCom webhooks for newly synced items")
    p_sync.add_argument("--notify-all", action="store_true", help="Send full top alerts instead of incremental new items")

    sub.add_parser("build-site", help="Rebuild dist/ and owner/ HTML pages from current snapshot and config")

    p_add = sub.add_parser("add-client", help="Register a paying customer and update break-even ledger")
    p_add.add_argument("--name", required=True, help="Customer or store name")
    p_add.add_argument(
        "--plan",
        required=True,
        choices=[
            "family_split",
            "trial_19_9",
            "pro_399",
            "agency_1299",
            "visual_pack",
            "report_199",
            "custom_299",
            "custom_599",
            "custom_gig",
        ],
    )
    p_add.add_argument("--paid", required=True, type=float, help="Amount received in CNY")
    p_add.add_argument("--days", type=int, default=30, help="Subscription duration in days")
    p_add.add_argument("--channel", default="wecom", choices=["feishu", "wecom", "custom", "none"])
    p_add.add_argument("--webhook", default="", help="Customer Feishu/WeCom webhook URL")
    p_add.add_argument("--platforms", default="", help="Comma-separated platforms, e.g. Shopify,Stripe")
    p_add.add_argument("--min-severity", default="warning", choices=["critical", "warning", "info"])

    sub.add_parser("revenue", help="Show Google AI Ultra break-even cash ledger")
    sub.add_parser("check-ultra", help="Verify $100/mo Developer Credit Gemini API connectivity")

    args = parser.parse_args(argv)
    root = args.root.resolve()
    if args.command == "sync":
        return cmd_sync(args, root)
    if args.command == "build-site":
        return cmd_build_site(args, root)
    if args.command == "add-client":
        return cmd_add_client(args, root)
    if args.command == "revenue":
        return cmd_revenue(args, root)
    if args.command == "check-ultra":
        return cmd_check_ultra(args, root)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
