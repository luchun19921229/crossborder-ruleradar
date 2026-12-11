"""Unit tests for RuleRadar core modules."""

from __future__ import annotations

from pathlib import Path

from ruleradar.analyzer import analyze_heuristic, extract_deadline
from ruleradar.fetcher import parse_feed_xml
from ruleradar.models import AnalyzedItem, FeedSource, RawFeedItem, RuleImpactCard
from ruleradar.notifier import build_feishu_payload, build_wecom_payload, render_daily_digest_markdown
from ruleradar.site_builder import build_static_site
from ruleradar.storage import RadarStorage


SAMPLE_RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Shopify Dev</title>
    <item>
      <title>Breaking: Checkout API 2026-04 deprecation notice</title>
      <link>https://shopify.dev/changelog/checkout-2026</link>
      <guid>shopify-2026-04-dep</guid>
      <pubDate>Thu, 10 Dec 2026 12:00:00 GMT</pubDate>
      <description>&lt;p&gt;Apps must migrate before 2026-04-01 to avoid breaking checkout scripts.&lt;/p&gt;</description>
    </item>
  </channel>
</rss>
"""

SAMPLE_ATOM = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>SP-API Releases</title>
  <entry>
    <id>tag:github.com,2008:Repository/123/v2.1.0</id>
    <updated>2026-12-09T08:30:00Z</updated>
    <link rel="alternate" href="https://github.com/amzn/selling-partner-api-models/releases/tag/v2.1.0" />
    <title>Release v2.1.0 Orders API update</title>
    <content type="html">&lt;p&gt;Updated tax compliance fields for EU orders.&lt;/p&gt;</content>
  </entry>
</feed>
"""


def test_parse_rss_and_atom() -> None:
    rss_src = FeedSource(
        id="shopify_dev",
        name="Shopify Dev",
        platform="Shopify",
        category="API",
        url="https://shopify.dev/changelog/feed.xml",
    )
    rss_items = parse_feed_xml(SAMPLE_RSS, rss_src, limit=5)
    assert len(rss_items) == 1
    assert rss_items[0].published_at == "2026-12-10"
    assert "must migrate before 2026-04-01" in rss_items[0].summary_raw

    atom_src = FeedSource(
        id="amazon_sp_api",
        name="Amazon SP-API",
        platform="Amazon SP-API",
        category="API",
        url="https://github.com/amzn/selling-partner-api-models/releases.atom",
    )
    atom_items = parse_feed_xml(SAMPLE_ATOM, atom_src, limit=5)
    assert len(atom_items) == 1
    assert atom_items[0].published_at == "2026-12-09"
    assert atom_items[0].link.endswith("v2.1.0")


def test_heuristic_analyzer_and_deadline() -> None:
    raw = RawFeedItem(
        item_id="abc123",
        source_id="shopify_dev",
        platform="Shopify",
        title="Breaking: Checkout API deprecation",
        link="https://shopify.dev/changelog/test",
        published_at="2026-12-10",
        summary_raw="Mandatory migration required before 2026-06-30 for all public apps.",
    )
    assert extract_deadline(raw.summary_raw) == "2026-06-30"
    card = analyze_heuristic(raw)
    assert card.severity == "critical"
    assert card.deadline == "2026-06-30"
    assert len(card.verification_steps_zh) == 3


def test_sqlite_dedup_and_snapshot(tmp_path: Path) -> None:
    storage = RadarStorage(
        db_path=tmp_path / "radar.db",
        snapshot_path=tmp_path / "latest.json",
    )
    item = AnalyzedItem(
        item_id="id_1",
        source_id="stripe_blog",
        platform="Stripe",
        title="Stripe Security Advisory",
        link="https://stripe.com/blog/test",
        published_at="2026-12-10",
        summary_raw="PCI update",
        analysis=RuleImpactCard(
            severity="critical",
            title_zh="Stripe 安全合规更新",
            affected_roles=["跨境收单与财务"],
            deadline="2026-12-31",
            impact_summary_zh="请检查收单接口版本。",
            verification_steps_zh=["核对密钥", "检查 Webhook"],
            tags=["安全与权限"],
        ),
        analyzer_mode="heuristic",
    )
    assert not storage.has_item("id_1")
    storage.upsert_items([item])
    assert storage.has_item("id_1")
    loaded = storage.load_snapshot()
    assert len(loaded) == 1
    assert loaded[0].analysis.title_zh == "Stripe 安全合规更新"


def test_notifiers_and_site_builder(tmp_path: Path) -> None:
    item = AnalyzedItem(
        item_id="id_2",
        source_id="woocommerce_dev",
        platform="WooCommerce",
        title="WooCommerce 9.5 Release",
        link="https://developer.woocommerce.com/test",
        published_at="2026-12-11",
        summary_raw="Checkout blocks improvements.",
        analysis=RuleImpactCard(
            severity="warning",
            title_zh="WooCommerce 结账区块行为调整",
            affected_roles=["WooCommerce独立站卖家"],
            deadline="立即生效 / 持续关注",
            impact_summary_zh="建议检查结账页兼容。",
            verification_steps_zh=["备份站点", "升级测试"],
            tags=["结账与支付"],
        ),
        analyzer_mode="curated",
    )
    feishu = build_feishu_payload([item], portal_url="https://example.com")
    assert feishu["msg_type"] == "interactive"
    wecom = build_wecom_payload([item])
    assert wecom["msgtype"] == "markdown"
    md = render_daily_digest_markdown([item], "2026-12-11")
    assert "WooCommerce 结账区块行为调整" in md

    out_html = build_static_site(
        [item],
        config={"brand_name": "RuleRadar Test", "pricing_individual": {"price": "¥399/年"}},
        dist_dir=tmp_path / "dist",
    )
    html_text = out_html.read_text(encoding="utf-8")
    assert "RuleRadar Test" in html_text
    assert "¥399/年" in html_text
    assert "WooCommerce 结账区块行为调整" in html_text
    assert (tmp_path / "dist" / "daily-digest.md").exists()
    assert (tmp_path / "dist" / "feed.json").exists()
    assert (tmp_path / "dist" / "calculator.html").exists()
    assert (tmp_path / "dist" / "portfolio.html").exists()
    assert not (tmp_path / "dist" / "promo-cards.html").exists()
    assert not (tmp_path / "dist" / "gig-factory-kit.html").exists()
    assert (tmp_path / "owner" / "promo-cards.html").exists()
    assert (tmp_path / "owner" / "gig-factory-kit.html").exists()
    promo_html = (tmp_path / "owner" / "promo-cards.html").read_text(encoding="utf-8")
    assert "\\n" not in promo_html
    assert "copyTextWithFallback" in promo_html


def test_sources_count_and_client_registry(tmp_path: Path) -> None:
    from ruleradar.clients import ClientRegistry
    from ruleradar.sources import DEFAULT_SOURCES

    assert len(DEFAULT_SOURCES) == 9

    registry = ClientRegistry(tmp_path / "clients.json")
    registry.add_client(
        name="Seller A",
        plan="trial_19_9",
        amount_paid_cny=19.9,
        days=30,
        channel="wecom",
        webhook_url="https://example.com/wecom",
        platforms=["Shopify"],
        min_severity="warning",
        today_iso="2026-12-12",
    )
    registry.add_client(
        name="Agency B",
        plan="agency_1299",
        amount_paid_cny=1299.0,
        days=365,
        channel="feishu",
        webhook_url="https://example.com/feishu",
        platforms=[],
        min_severity="info",
        today_iso="2026-12-12",
    )
    summary = registry.revenue_summary(today_iso="2026-12-12")
    assert summary["total_paid_cny"] == 1318.9
    assert summary["remaining_to_break_even_cny"] == 131.1
    assert summary["active_count"] == 2

    # Same customer buying two custom_gig orders must accumulate, not overwrite
    registry.add_client(
        name="Repeat Buyer",
        plan="custom_gig",
        amount_paid_cny=299.0,
        days=30,
        channel="none",
        today_iso="2026-12-12",
    )
    registry.add_client(
        name="Repeat Buyer",
        plan="custom_gig",
        amount_paid_cny=599.0,
        days=30,
        channel="none",
        today_iso="2026-12-12",
    )
    summary2 = registry.revenue_summary(today_iso="2026-12-12")
    assert summary2["total_orders"] == 4
    assert summary2["total_paid_cny"] == 2216.9
    assert summary2["remaining_to_break_even_cny"] == 0.0

    active = registry.active_webhook_clients(today_iso="2026-12-12")
    assert len(active) == 2

    shopify_crit = AnalyzedItem(
        item_id="s1",
        source_id="shopify_dev",
        platform="Shopify",
        title="Breaking",
        link="https://shopify.dev/1",
        published_at="2026-12-12",
        summary_raw="Test",
        analysis=RuleImpactCard(
            severity="critical",
            title_zh="高危",
            affected_roles=["Shopify独立站卖家"],
            deadline="2026-12-31",
            impact_summary_zh="测试",
            verification_steps_zh=["测试1"],
            tags=["API变更/废弃"],
        ),
        analyzer_mode="curated",
    )
    paypal_info = AnalyzedItem(
        item_id="p1",
        source_id="paypal_status",
        platform="PayPal",
        title="Info",
        link="https://paypal-status.com/1",
        published_at="2026-12-12",
        summary_raw="Test",
        analysis=RuleImpactCard(
            severity="info",
            title_zh="常规",
            affected_roles=["跨境收单与财务"],
            deadline="已恢复",
            impact_summary_zh="测试",
            verification_steps_zh=["测试1"],
            tags=["结账与支付"],
        ),
        analyzer_mode="curated",
    )
    seller_a = next(c for c in active if c.name == "Seller A")
    scoped = registry.filter_items_for_client([shopify_crit, paypal_info], seller_a)
    assert [i.item_id for i in scoped] == ["s1"]


def test_workspace_ai_team_roster_and_skills() -> None:
    import json

    repo_root = Path(__file__).resolve().parent.parent
    roster_file = repo_root / "team_roster.json"
    assert roster_file.exists()
    roster = json.loads(roster_file.read_text(encoding="utf-8"))
    assert len(roster) == 13
    for member in roster:
        skill_path = repo_root / member["skill_path"]
        assert skill_path.exists(), f"Missing {skill_path}"
        content = skill_path.read_text(encoding="utf-8")
        assert content.startswith("---\n")
        assert f"name: {member['skill_name']}" in content


def test_excel_reconcile_starter(tmp_path: Path) -> None:
    import importlib.util

    repo_root = Path(__file__).resolve().parent.parent
    mod_path = repo_root / "gig_templates" / "excel_reconcile_starter.py"
    spec = importlib.util.spec_from_file_location("excel_reconcile_starter", mod_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    import sys
    sys.modules["excel_reconcile_starter"] = mod
    spec.loader.exec_module(mod)

    orders_csv = tmp_path / "orders.csv"
    gateway_csv = tmp_path / "gateway.csv"
    orders_csv.write_text(
        "order_id,total_amount\nORD-1,100.00\nORD-2,200.00\nORD-3,50.00\n",
        encoding="utf-8",
    )
    gateway_csv.write_text(
        "order_id,gross_amount\nORD-1,100.00\nORD-2,175.00\nORD-4,88.00\n",
        encoding="utf-8",
    )
    out_csv = tmp_path / "diff.csv"
    out_md = tmp_path / "report.md"
    diffs = mod.reconcile_csv(orders_csv, gateway_csv, out_csv, out_md)
    diff_ids = {d.order_id for d in diffs}
    assert diff_ids == {"ORD-2", "ORD-3", "ORD-4"}
    assert out_csv.exists()
    assert out_md.exists()


def test_live_gig_scorer_and_media_assets() -> None:
    import importlib.util
    import sys

    repo_root = Path(__file__).resolve().parent.parent
    mod_path = repo_root / "scripts" / "scout_live_gigs.py"
    spec = importlib.util.spec_from_file_location("scout_live_gigs", mod_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["scout_live_gigs"] = mod
    spec.loader.exec_module(mod)

    score, matched, quote = mod.score_gig_topic(
        "急求 Python 跨境 Shopify 订单与 Stripe 对账 CSV 脚本",
        "需要自动输出差异报表",
    )
    assert score >= 15
    assert "shopify" in matched
    assert "对账" in matched
    assert quote == "¥599"


def test_evolution_engine_and_reflection_memory(tmp_path: Path) -> None:
    import importlib.util
    import json
    import sys

    repo_root = Path(__file__).resolve().parent.parent
    mod_path = repo_root / "scripts" / "evolution_engine.py"
    spec = importlib.util.spec_from_file_location("evolution_engine", mod_path)
    assert spec and spec.loader
    evo = importlib.util.module_from_spec(spec)
    sys.modules["evolution_engine"] = evo
    spec.loader.exec_module(evo)

    mem_file = tmp_path / "MEMORY_LESSONS.md"
    added1 = evo.append_unique_lessons(mem_file, ["保持测试通过再提交", "保持测试通过再提交"], "2026-12-12")
    assert added1 == 1
    added2 = evo.append_unique_lessons(mem_file, ["保持测试通过再提交", "只接高确定性急单"], "2026-12-13")
    assert added2 == 1

    bl_file = tmp_path / "BACKLOG.json"
    m1 = evo.merge_backlog(
        bl_file,
        [{"id": "t1", "title": "Fix filter", "risk_level": "safe_local", "rationale": "better leads"}],
        "2026-12-12",
    )
    assert m1 == 1
    m2 = evo.merge_backlog(
        bl_file,
        [
            {"id": "t1", "title": "Duplicate", "risk_level": "safe_local", "rationale": "skip"},
            {"id": "t2", "title": "Need key", "risk_level": "needs_human", "rationale": "human"},
        ],
        "2026-12-13",
    )
    assert m2 == 1
    loaded = json.loads(bl_file.read_text(encoding="utf-8"))
    assert len(loaded) == 2

    assert (repo_root / "reflections" / "MEMORY_LESSONS.md").exists()
    assert (repo_root / "reflections" / "NEXT_ITERATION_BACKLOG.json").exists()


def test_hardened_gig_filtering_and_truthful_readiness() -> None:
    import importlib.util
    import sys

    repo_root = Path(__file__).resolve().parent.parent
    mod_path = repo_root / "scripts" / "scout_live_gigs.py"
    spec = importlib.util.spec_from_file_location("scout_live_gigs", mod_path)
    assert spec and spec.loader
    scout = importlib.util.module_from_spec(spec)
    sys.modules["scout_live_gigs"] = scout
    spec.loader.exec_module(scout)

    # Reject HR recruiting & competitor posts
    s1, _, _ = scout.score_gig_topic("滴滴国际化现金贷团队组内急招直推，求研发简历", "25k-45k", "v2ex_jobs")
    assert s1 == -1
    s2, _, _ = scout.score_gig_topic("[北京][头部量化私募] C++ 系统工程师", "岗位职责：全职", "v2ex_jobs")
    assert s2 == -1
    s3, _, _ = scout.score_gig_topic("个人接单承接Python爬虫脚本开发", "长期有效", "v2ex_outsourcing")
    assert s3 == -1

    # Route scenario-specific replies
    reply_reconcile = scout._draft_reply("Shopify 对账 CSV 清洗", "多表金额核对", "¥599")
    assert "10 行脱敏表头" in reply_reconcile
    reply_monitor = scout._draft_reply("监控官网价格变动推送飞书", "爬虫", "¥299")
    assert "目标公开链接" in reply_monitor

    # Truthful commercial readiness check
    hb_path = repo_root / "scripts" / "trial_heartbeat.py"
    hb_spec = importlib.util.spec_from_file_location("trial_heartbeat", hb_path)
    assert hb_spec and hb_spec.loader
    hb = importlib.util.module_from_spec(hb_spec)
    sys.modules["trial_heartbeat"] = hb
    hb_spec.loader.exec_module(hb)
    ready, missing = hb._check_commercial_readiness()
    assert isinstance(ready, bool)
    assert isinstance(missing, list)
