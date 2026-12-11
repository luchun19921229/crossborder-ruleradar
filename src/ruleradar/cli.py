"""CLI entrypoint for RuleRadar."""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

from ruleradar.analyzer import analyze_item
from ruleradar.fetcher import fetch_all_sources
from ruleradar.models import AnalyzedItem
from ruleradar.notifier import dispatch_webhooks
from ruleradar.site_builder import build_static_site
from ruleradar.sources import DEFAULT_SOURCES
from ruleradar.storage import RadarStorage


def _load_dotenv(env_path: Path) -> None:
    """Minimal .env loader without extra dependencies."""
    if not env_path.exists():
        return
    import os

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ and val:
            os.environ[key] = val


def _load_config(config_path: Path) -> dict:
    if config_path.exists():
        return json.loads(config_path.read_text(encoding="utf-8"))
    return {}


def cmd_sync(args: argparse.Namespace, root: Path) -> int:
    _load_dotenv(root / ".env")
    storage = RadarStorage(
        db_path=root / "data" / "ruleradar.db",
        snapshot_path=root / "data" / "latest_items.json",
    )
    existing_map = {item.item_id: item for item in storage.load_snapshot()}

    raw_items = fetch_all_sources(DEFAULT_SOURCES, limit_per_source=args.limit_per_source)
    print(f"Fetched {len(raw_items)} live items from {len(DEFAULT_SOURCES)} sources.")

    analyzed_batch: list[AnalyzedItem] = []
    new_count = 0
    for raw in raw_items:
        if not args.force and raw.item_id in existing_map:
            analyzed_batch.append(existing_map[raw.item_id])
            continue
        analyzed = analyze_item(raw)
        analyzed_batch.append(analyzed)
        new_count += 1

    storage.upsert_items(analyzed_batch)
    all_items = storage.load_snapshot()
    config = _load_config(root / "config.json")
    out_html = build_static_site(all_items, config=config, dist_dir=root / "dist")
    print(f"Processed {new_count} new/updated items. Total stored: {len(all_items)}.")
    print(f"Built static site: {out_html}")

    if args.notify:
        results = dispatch_webhooks(all_items)
        print(f"Webhook dispatch results: {results}")
    return 0


def cmd_build_site(args: argparse.Namespace, root: Path) -> int:
    storage = RadarStorage(
        db_path=root / "data" / "ruleradar.db",
        snapshot_path=root / "data" / "latest_items.json",
    )
    items = storage.load_snapshot()
    if items:
        storage.upsert_items(items)
    config = _load_config(root / "config.json")
    out_html = build_static_site(items, config=config, dist_dir=root / "dist")
    print(f"Rebuilt site with {len(items)} items -> {out_html}")
    return 0


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(prog="ruleradar", description="RuleRadar 出海合规哨兵 CLI")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Project root directory")

    sub = parser.add_subparsers(dest="command", required=True)
    p_sync = sub.add_parser("sync", help="Fetch live feeds, analyze, update DB/snapshot, and build site")
    p_sync.add_argument("--limit-per-source", type=int, default=4)
    p_sync.add_argument("--force", action="store_true", help="Re-analyze existing items")
    p_sync.add_argument("--notify", action="store_true", help="Send configured Feishu/WeCom webhooks")

    sub.add_parser("build-site", help="Rebuild dist/index.html, feed.json, and daily-digest.md from snapshot")

    args = parser.parse_args(argv)
    root = args.root.resolve()
    if args.command == "sync":
        return cmd_sync(args, root)
    if args.command == "build-site":
        return cmd_build_site(args, root)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
