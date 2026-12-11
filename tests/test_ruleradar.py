"""Comprehensive regression tests for RuleRadar core, templates, CI, and autopilot."""

from __future__ import annotations

import ast
import importlib.util
import json
from pathlib import Path
import py_compile
import sys
import time
import warnings

import httpx
import pytest

from ruleradar.analyzer import analyze_heuristic, extract_deadline
from ruleradar.cli import main as cli_main
from ruleradar.clients import ClientRegistry
from ruleradar.fetcher import parse_feed_xml
from ruleradar.models import AnalyzedItem, FeedSource, RawFeedItem, RuleImpactCard
from ruleradar.notifier import (
    build_feishu_payload,
    build_wecom_payload,
    dispatch_webhooks,
    render_daily_digest_markdown,
)
from ruleradar.site_builder import build_static_site
from ruleradar.sources import DEFAULT_SOURCES
from ruleradar.storage import RadarStorage


REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_script_module(name: str, rel_path: str):
    mod_path = REPO_ROOT / rel_path
    spec = importlib.util.spec_from_file_location(name, mod_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _make_item(
    item_id: str,
    *,
    platform: str = "Shopify",
    severity: str = "critical",
    mode: str = "gemini",
    title_zh: str = "测试合规更新",
) -> AnalyzedItem:
    return AnalyzedItem(
        item_id=item_id,
        source_id="shopify_dev",
        platform=platform,
        title=f"Breaking change {item_id}",
        link=f"https://example.com/{item_id}",
        published_at="2026-12-11",
        summary_raw="Mandatory update.",
        analysis=RuleImpactCard(
            severity=severity,  # type: ignore[arg-type]
            title_zh=title_zh,
            affected_roles=["Shopify独立站卖家"],
            deadline="2026-12-31",
            impact_summary_zh="需尽快升级核对。",
            verification_steps_zh=["核对接口版本"],
            tags=["结账与支付"],
        ),
        analyzer_mode=mode,  # type: ignore[arg-type]
    )


def test_parse_rss_dc_date_and_bom() -> None:
    rss_with_bom_and_dc = (
        "\ufeff<?xml version=\"1.0\" encoding=\"UTF-8\"?>"
        "<rss version=\"2.0\" xmlns:dc=\"http://purl.org/dc/elements/1.1/\">"
        "<channel><title>Shopify</title><item>"
        "<title>Partial Waive Balance</title>"
        "<link>https://shopify.dev/changelog/1</link>"
        "<guid>guid-bom-dc-1</guid>"
        "<dc:date>2026-12-10T14:22:00Z</dc:date>"
        "<description>&lt;p&gt;Check write-off report before 2026-12-31.&lt;/p&gt;</description>"
        "</item></channel></rss>"
    )
    src = FeedSource(
        id="shopify_dev",
        name="Shopify Dev",
        platform="Shopify",
        category="API",
        url="https://shopify.dev/changelog/feed.xml",
    )
    items = parse_feed_xml(rss_with_bom_and_dc, src, limit=5)
    assert len(items) == 1
    assert items[0].published_at == "2026-12-10"
    assert "write-off report" in items[0].summary_raw


def test_notifier_rejects_http_200_errors_and_caps_wecom_utf8_bytes(monkeypatch: pytest.MonkeyPatch) -> None:
    # 1. WeCom payload with huge Chinese text must stay strictly <= 4096 UTF-8 bytes
    long_items = [
        _make_item(f"id_{idx}", title_zh="独立站合规排查告警" + "字" * 20)
        for idx in range(6)
    ]
    for it in long_items:
        it.analysis.verification_steps_zh = ["请检查" + "细节" * 350]
    wecom_payload = build_wecom_payload(long_items)
    byte_len = len(wecom_payload["markdown"]["content"].encode("utf-8"))
    assert byte_len <= 4096

    # 2. HTTP 200 JSON error responses from Feishu / WeCom must fail (return False, not True)
    class FakeResp:
        def __init__(self, body: dict) -> None:
            self._body = body

        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            return self._body

    class FakeClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, url: str, json: dict):
            if "feishu" in url:
                return FakeResp({"code": 19024, "msg": "Key Words Not Found"})
            return FakeResp({"errcode": 93000, "errmsg": "invalid webhook url"})

    monkeypatch.setattr(httpx, "Client", FakeClient)
    monkeypatch.setenv("FEISHU_WEBHOOK_URL", "https://open.feishu.cn/open-apis/bot/v2/hook/bad")
    monkeypatch.setenv("WECOM_WEBHOOK_URL", "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=bad")

    res = dispatch_webhooks([_make_item("g1", mode="gemini")], allow_heuristic=False)
    assert res == {"feishu": False, "wecom": False}

    # 3. Heuristic items must NOT be sent when allow_heuristic=False
    res_heur = dispatch_webhooks([_make_item("h1", mode="heuristic")], allow_heuristic=False)
    assert res_heur == {}


def test_cli_sync_incremental_notify_and_require_llm_guard(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "config.json").write_text(
        (REPO_ROOT / "config.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    sample_raw = RawFeedItem(
        item_id="new_item_1",
        source_id="shopify_dev",
        platform="Shopify",
        title="Checkout API update",
        link="https://shopify.dev/changelog/x",
        published_at="2026-12-11",
        summary_raw="Update before 2026-12-31.",
    )
    monkeypatch.setattr("ruleradar.cli.fetch_all_sources", lambda *a, **k: [sample_raw])
    monkeypatch.setenv("GEMINI_API_KEY", "fake-test-key")
    monkeypatch.setenv("FEISHU_WEBHOOK_URL", "https://open.feishu.cn/open-apis/bot/v2/hook/ok")

    dispatched_batches: list[list[str]] = []

    def fake_dispatch(items, portal_url="", clients=None, allow_heuristic=False):
        dispatched_batches.append([i.item_id for i in items])
        return {"feishu": True}

    monkeypatch.setattr("ruleradar.cli.dispatch_webhooks", fake_dispatch)

    # First, simulate LLM failure with --require-llm -> must NOT permanently cache heuristic garbage
    def failing_gemini(*args, **kwargs):
        raise RuntimeError("429 Quota exceeded")

    monkeypatch.setattr("ruleradar.analyzer.analyze_with_gemini", failing_gemini)
    rc_sync = cli_main(["--root", str(tmp_path), "sync", "--require-llm", "--notify"])
    assert rc_sync == 0
    storage = RadarStorage(tmp_path / "data" / "ruleradar.db", tmp_path / "data" / "latest_items.json")
    assert not storage.has_item("new_item_1")
    assert dispatched_batches == []

    # Now LLM succeeds -> saved AND notified once; second run with no new items sends 0 notifications!
    monkeypatch.setattr(
        "ruleradar.analyzer.analyze_with_gemini",
        lambda item, **kw: analyze_heuristic(item),
    )
    assert cli_main(["--root", str(tmp_path), "sync", "--require-llm", "--notify"]) == 0
    assert storage.has_item("new_item_1")
    assert dispatched_batches == [["new_item_1"]]

    # Second run with same feed items must skip duplicate webhook spam
    assert cli_main(["--root", str(tmp_path), "sync", "--require-llm", "--notify"]) == 0
    assert dispatched_batches == [["new_item_1"]]


def test_clients_monthly_revenue_isolation_and_expanded_plans(tmp_path: Path) -> None:
    assert len(DEFAULT_SOURCES) == 9
    registry = ClientRegistry(tmp_path / "clients.json")
    registry.add_client(
        name="Dec Friend",
        plan="family_split",
        amount_paid_cny=120.0,
        days=90,
        channel="none",
        today_iso="2026-12-12",
    )
    registry.add_client(
        name="Dec Visual",
        plan="visual_pack",
        amount_paid_cny=99.0,
        days=30,
        channel="none",
        today_iso="2026-12-15",
    )
    registry.add_client(
        name="Jan Reconcile",
        plan="custom_599",
        amount_paid_cny=599.0,
        days=30,
        channel="none",
        today_iso="2027-01-05",
    )

    dec_sum = registry.revenue_summary(today_iso="2026-12-20")
    assert dec_sum["billing_month"] == "2026-12"
    assert dec_sum["total_paid_cny"] == 219.0
    assert dec_sum["total_orders"] == 2

    jan_sum = registry.revenue_summary(today_iso="2027-01-10")
    assert jan_sum["billing_month"] == "2027-01"
    assert jan_sum["total_paid_cny"] == 599.0
    assert jan_sum["total_orders"] == 1
    assert jan_sum["lifetime_paid_cny"] == 818.0
    assert jan_sum["lifetime_orders"] == 3


def test_price_monitor_strips_scripts_and_preserves_state_on_notify_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mod = _load_script_module("price_monitor_starter", "gig_templates/price_monitor_starter.py")
    state_file = tmp_path / "monitor_state.json"

    html_pages = [
        "<html><head><style>.a{color:red}</style></head><body><h1>Widget</h1><p>Price: $49.00</p><script>window.nonce='111';</script></body></html>",
        "<html><head><style>.a{color:blue}</style></head><body><h1>Widget</h1><p>Price: $49.00</p><script>window.nonce='222';</script></body></html>",
        "<html><body><h1>Widget</h1><p>Price: $39.00</p><script>window.nonce='333';</script></body></html>",
    ]
    call_idx = {"i": 0}
    webhook_ok = {"allow": False}

    class FakeResp:
        def __init__(self, text: str = "", body: dict | None = None) -> None:
            self.text = text
            self._body = body or {}

        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            return self._body

    class FakeClient:
        def __init__(self, *args, **kwargs) -> None:
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def get(self, url: str):
            txt = html_pages[call_idx["i"]]
            call_idx["i"] += 1
            return FakeResp(text=txt)

        def post(self, url: str, json: dict):
            if webhook_ok["allow"]:
                return FakeResp(body={"code": 0})
            return FakeResp(body={"code": 19001, "msg": "bad signature"})

    monkeypatch.setattr(httpx, "Client", FakeClient)

    # Pass 1: baseline capture with alert_on_init=False does NOT notify and saves digest for $49.00
    assert mod.run_once("https://shop.test/p", state_file, webhook_url="https://open.feishu.cn/hook", alert_on_init=False) is False
    baseline_digest = json.loads(state_file.read_text(encoding="utf-8"))["digest"]

    # Pass 2: only <script> nonce and <style> changed -> MUST report False (no false alarm!)
    assert mod.run_once("https://shop.test/p", state_file, webhook_url="https://open.feishu.cn/hook") is False

    # Pass 3: real price drop to $39.00, but Feishu HTTP 200 fails -> MUST raise and keep old baseline_digest!
    with pytest.raises(RuntimeError, match="Feishu webhook error"):
        mod.run_once("https://shop.test/p", state_file, webhook_url="https://open.feishu.cn/hook")
    assert json.loads(state_file.read_text(encoding="utf-8"))["digest"] == baseline_digest

    # Pass 4: retry when webhook succeeds -> notifies and updates state
    call_idx["i"] = 2
    webhook_ok["allow"] = True
    assert mod.run_once("https://shop.test/p", state_file, webhook_url="https://open.feishu.cn/hook") is True
    assert json.loads(state_file.read_text(encoding="utf-8"))["digest"] != baseline_digest


def test_excel_reconcile_custom_columns_gbk_and_dirty_amounts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mod = _load_script_module("excel_reconcile_starter", "gig_templates/excel_reconcile_starter.py")
    orders_csv = tmp_path / "orders_gbk.csv"
    gateway_csv = tmp_path / "gateway.csv"
    orders_csv.write_bytes(
        (
            "订单编号,实付总额\n"
            "ORD-1,\"USD 1,200.00\"\n"
            "ORD-2,(12.50)\n"
            "ORD-3,N/A\n"
            "ORD-4,88.00\n"
        ).encode("gb18030")
    )
    gateway_csv.write_text(
        "tx_ref,net_val\nORD-1,1200.00\nORD-2,-12.50\nORD-4,70.00\n",
        encoding="utf-8-sig",
    )
    out_csv = tmp_path / "nested_csv" / "diff.csv"
    out_md = tmp_path / "nested_md" / "report.md"

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "excel_reconcile_starter.py",
            "--orders",
            str(orders_csv),
            "--gateway",
            str(gateway_csv),
            "--order-key",
            "订单编号",
            "--order-amount-col",
            "实付总额",
            "--gateway-key",
            "tx_ref",
            "--gateway-amount-col",
            "net_val",
            "--out-csv",
            str(out_csv),
            "--out-md",
            str(out_md),
        ],
    )
    assert mod.main() == 0
    assert out_csv.exists()
    assert out_md.exists()
    md_text = out_md.read_text(encoding="utf-8")
    assert "ORD-4" in md_text
    assert "ORD-1" not in md_text
    assert "ORD-2" not in md_text


def test_scout_live_gigs_blocks_all_real_v2ex_noise() -> None:
    scout = _load_script_module("scout_live_gigs", "scripts/scout_live_gigs.py")
    now_ts = int(time.time())

    bad_cases = [
        ("[北京][头部量化私募] C++ 系统工程师 & 数据架构师", "工作内容：高频交易系统开发与投研数据清洗 Python 工具"),
        ("[项目外包] 寻找专业 GIS 团队｜海洋渔业大数据与海陆一体化平台", "海陆一体化平台招投标开发"),
        ("「长期采购」Agent RL 环境（私有代码库 / three.js / 终端任务等）", "长期采购自动判分环境"),
        ("外包任务：交付稳定 Gemini 中转站信息；号池解决方案 10000 元", "需要稳定中转站号池"),
        ("普通吐槽帖", "请联系 test@gmail.com 查看 detail，没有外包需求"),
        ("急求 Shopify CSV 对账脚本", "上周的旧帖子", now_ts - 80 * 3600),
    ]
    for case in bad_cases:
        title, content = case[0], case[1]
        cts = case[2] if len(case) > 2 else now_ts
        score, _, _ = scout.score_gig_topic(title, content, created_ts=cts, now_ts=now_ts)
        assert score < 6, f"Expected rejection for: {title}"

    # Valid fresh lightweight outsourcing request MUST pass without any draft_reply key
    s_ok, matched, fit = scout.score_gig_topic(
        "急求 Python 跨境 Shopify 订单与 Stripe 对账 CSV 脚本",
        "需要自动输出差异报表，明天交付",
        created_ts=now_ts - 3600,
        now_ts=now_ts,
    )
    assert s_ok >= 15
    assert "shopify" in matched
    assert "对账" in matched
    assert "¥599" in fit
    assert not hasattr(scout, "_draft_reply")


def test_html_unified_pricing_no_xss_no_fake_roas(tmp_path: Path) -> None:
    config = json.loads((REPO_ROOT / "config.json").read_text(encoding="utf-8"))
    item = _make_item("html_1", mode="curated")
    rev = {
        "billing_month": "2026-12",
        "monthly_cost_cny": 1450.0,
        "total_paid_cny": 299.0,
        "remaining_to_break_even_cny": 1151.0,
        "recovery_pct": 20.6,
        "total_orders": 1,
        "expiring_within_3d": ["<script>alert(1)</script>"],
    }
    build_static_site([item], config=config, dist_dir=tmp_path / "dist", revenue_summary=rev)

    calc_html = (tmp_path / "dist" / "calculator.html").read_text(encoding="utf-8")
    assert "99.9" not in calc_html
    assert "无法回本（单品广告前已亏损）" in calc_html

    port_html = (tmp_path / "dist" / "portfolio.html").read_text(encoding="utf-8")
    promo_html = (tmp_path / "owner" / "promo-cards.html").read_text(encoding="utf-8")
    kit_html = (tmp_path / "owner" / "gig-factory-kit.html").read_text(encoding="utf-8")

    for doc in (port_html, promo_html, kit_html):
        assert "¥299 一口价" in doc
        assert "¥599 一口价" in doc

    assert "<script>alert(1)</script>" not in kit_html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in kit_html
    assert "localStorage" not in kit_html
    assert "299.00" in kit_html


def test_daily_radar_ci_has_pages_environment_and_require_llm() -> None:
    yml = (REPO_ROOT / ".github" / "workflows" / "daily_radar.yml").read_text(encoding="utf-8")
    assert "name: github-pages" in yml
    assert "--require-llm" in yml
    assert "deploy-pages@v4" in yml


def test_no_syntax_warnings_and_no_hardcoded_user_paths() -> None:
    std_py_files = (
        list((REPO_ROOT / "src" / "ruleradar").glob("*.py"))
        + list((REPO_ROOT / "scripts").glob("*.py"))
        + list((REPO_ROOT / "gig_templates").glob("*.py"))
    )
    wf_py_files = list((REPO_ROOT / "workflows").glob("*.py"))
    assert std_py_files and wf_py_files
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", SyntaxWarning)
        for path in std_py_files:
            content = path.read_text(encoding="utf-8")
            assert "/Users/mr.lcccc" not in content, f"Hardcoded user path in {path}"
            py_compile.compile(str(path), doraise=True)
        for path in wf_py_files:
            content = path.read_text(encoding="utf-8")
            assert "/Users/mr.lcccc" not in content, f"Hardcoded user path in {path}"
            compile(content, str(path), "exec", flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
    syntax_warnings = [w for w in caught if issubclass(w.category, SyntaxWarning)]
    assert not syntax_warnings, f"SyntaxWarnings found: {[str(w.message) for w in syntax_warnings]}"


def test_lean_team_roster_and_autopilot_dedup(tmp_path: Path) -> None:
    roster = json.loads((REPO_ROOT / "team_roster.json").read_text(encoding="utf-8"))
    assert len(roster) == 4
    for member in roster:
        assert (REPO_ROOT / member["skill_path"]).exists()

    autopilot = _load_script_module("autopilot_tick", "scripts/autopilot_tick.py")
    mem_file = tmp_path / "MEM.md"
    assert autopilot.append_unique_lessons(mem_file, ["先校验 API 返回码再落盘！"], "2026-12-12") == 1
    assert autopilot.append_unique_lessons(mem_file, ["先校验API返回码再落盘"], "2026-12-13") == 0

    bl_file = tmp_path / "BL.json"
    assert autopilot.merge_backlog(
        bl_file,
        [{"id": "a1", "title": "配置真实微信号与收款码", "risk_level": "needs_human", "rationale": "x"}],
        "2026-12-12",
    ) == 1
    assert autopilot.merge_backlog(
        bl_file,
        [{"id": "a2_different_id", "title": "配置真实微信号与收款码！", "risk_level": "needs_human", "rationale": "y"}],
        "2026-12-13",
    ) == 0

    deadline_val = extract_deadline("Must migrate before 2026-06-30")
    assert deadline_val == "2026-06-30"
    assert build_feishu_payload([_make_item("f1")])["msg_type"] == "interactive"
    assert "测试合规更新" in render_daily_digest_markdown([_make_item("d1")], "2026-12-12")
