"""Run real end-to-end dry-runs of the 10-minute fulfillment starter scripts."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent
PROOF_DIR = ROOT / "trial_run_24h" / "dry_run_proof"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def run_reconcile_dry_run() -> dict:
    PROOF_DIR.mkdir(parents=True, exist_ok=True)
    orders_csv = PROOF_DIR / "sample_shopify_orders.csv"
    stripe_csv = PROOF_DIR / "sample_stripe_payouts.csv"
    out_csv = PROOF_DIR / "reconcile_diff.csv"
    out_md = PROOF_DIR / "reconcile_report.md"

    orders_csv.write_text(
        "order_id,total_amount\n"
        "SH-1001,129.00\n"
        "SH-1002,89.50\n"
        "SH-1003,240.00\n"  # Partial waive in Shopify, gateway paid 190.00
        "SH-1004,69.00\n"
        "SH-1005,155.00\n"  # Missing in Stripe
        "SH-1006,75.00\n"
        "SH-1007,310.00\n"  # Refund discrepancy
        "SH-1008,49.00\n"
        "SH-1009,199.00\n"
        "SH-1010,112.00\n",
        encoding="utf-8",
    )
    stripe_csv.write_text(
        "order_id,gross_amount\n"
        "SH-1001,129.00\n"
        "SH-1002,89.50\n"
        "SH-1003,190.00\n"
        "SH-1004,69.00\n"
        "SH-1006,75.00\n"
        "SH-1007,260.00\n"
        "SH-1008,49.00\n"
        "SH-1009,199.00\n"
        "SH-1010,112.00\n"
        "SH-9999,64.00\n",  # Gateway has orphan payout missing in orders
        encoding="utf-8",
    )

    mod = _load_module(
        "excel_reconcile_starter",
        ROOT / "gig_templates" / "excel_reconcile_starter.py",
    )
    diffs = mod.reconcile_csv(orders_csv, stripe_csv, out_csv, out_md)
    diff_ids = {d.order_id for d in diffs}
    assert diff_ids == {"SH-1003", "SH-1005", "SH-1007", "SH-9999"}, f"Unexpected diffs: {diff_ids}"
    print(f"✅ Dry-Run 1 (Finance Reconcile): caught {len(diffs)} discrepancies -> {out_csv.name}, {out_md.name}")
    return {"discrepancies": len(diffs), "diff_ids": sorted(diff_ids)}


def run_monitor_dry_run() -> dict:
    PROOF_DIR.mkdir(parents=True, exist_ok=True)
    state_file = PROOF_DIR / "monitor_state.json"
    if state_file.exists():
        state_file.unlink()

    mod = _load_module(
        "price_monitor_starter",
        ROOT / "gig_templates" / "price_monitor_starter.py",
    )
    target_url = "https://shopify.dev/changelog/feed.xml"
    baseline_changed = mod.run_once(
        target_url,
        state_file,
        pattern=r"Shopify[^\s<]{0,20}|202[67]-\d{2}",
        alert_on_init=False,
    )
    second_changed = mod.run_once(
        target_url,
        state_file,
        pattern=r"Shopify[^\s<]{0,20}|202[67]-\d{2}",
        alert_on_init=False,
    )
    assert baseline_changed is False, "Initial baseline capture should stay silent when alert_on_init=False"
    assert second_changed is False, "Second immediate pass should report no change"
    import json
    state_data = json.loads(state_file.read_text(encoding="utf-8"))
    assert len(state_data.get("matches", [])) > 0, "Expected non-empty regex matches"
    print(f"✅ Dry-Run 2 (Webpage Monitor): baseline=silent(False), pass2=idempotent(False) -> {state_file.name}")
    return {"baseline_changed": baseline_changed, "second_changed": second_changed}


def main() -> int:
    run_reconcile_dry_run()
    run_monitor_dry_run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
