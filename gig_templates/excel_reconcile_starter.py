"""Reusable 10-minute fulfillment starter for ¥599 e-commerce order vs gateway reconciliation gigs."""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import logging
from pathlib import Path
import re

logger = logging.getLogger(__name__)

_CURRENCY_CLEAN_RE = re.compile(r"(?:USD|CNY|RMB|EUR|GBP|HKD|JPY|[¥$€£,\s])", re.IGNORECASE)


@dataclass
class Discrepancy:
    order_id: str
    issue: str
    order_amount: float
    gateway_net: float
    diff: float


def _parse_amount(raw: str | None) -> float | None:
    """Parse messy currency/accounting values like 'USD 1,234.50' or '(12.50)'; return None for non-numeric."""
    text = (raw or "").strip()
    if not text or text.lower() in {"-", "--", "n/a", "na", "null", "none"}:
        return None
    negative = False
    if text.startswith("(") and text.endswith(")"):
        negative = True
        text = text[1:-1].strip()
    cleaned = _CURRENCY_CLEAN_RE.sub("", text)
    if not cleaned:
        return None
    try:
        val = float(cleaned)
    except ValueError:
        return None
    return -val if negative else val


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    """Read CSV trying UTF-8-SIG first and falling back to GB18030 for Chinese Excel exports."""
    for enc in ("utf-8-sig", "gb18030"):
        try:
            with path.open("r", encoding=enc, newline="") as f:
                return list(csv.DictReader(f))
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("utf-8-sig/gb18030", b"", 0, 1, f"Unable to decode {path}")


def _load_csv_map(path: Path, key_col: str, val_col: str) -> dict[str, float]:
    records: dict[str, float] = {}
    skipped = 0
    for row in _read_csv_rows(path):
        k = (row.get(key_col) or "").strip()
        if not k:
            continue
        parsed = _parse_amount(row.get(val_col))
        if parsed is None:
            skipped += 1
            continue
        records[k] = records.get(k, 0.0) + parsed
    if skipped:
        logger.warning("%s: skipped %d rows with non-numeric '%s' values.", path.name, skipped, val_col)
    return records


def reconcile_csv(
    orders_csv: Path,
    gateway_csv: Path,
    out_csv: Path,
    out_md: Path,
    order_key: str = "order_id",
    order_amount_col: str = "total_amount",
    gateway_key: str = "order_id",
    gateway_amount_col: str = "gross_amount",
    tolerance: float = 0.05,
) -> list[Discrepancy]:
    """Compare store orders CSV against payment gateway CSV and output discrepancies."""
    orders = _load_csv_map(orders_csv, order_key, order_amount_col)
    gateway = _load_csv_map(gateway_csv, gateway_key, gateway_amount_col)

    all_ids = sorted(set(orders) | set(gateway))
    discrepancies: list[Discrepancy] = []

    for oid in all_ids:
        o_amt = round(orders.get(oid, 0.0), 2)
        g_amt = round(gateway.get(oid, 0.0), 2)
        diff = round(o_amt - g_amt, 2)
        if oid not in gateway:
            discrepancies.append(Discrepancy(oid, "平台有订单但支付网关无入账", o_amt, 0.0, diff))
        elif oid not in orders:
            discrepancies.append(Discrepancy(oid, "网关有入账但店铺订单表缺失", 0.0, g_amt, diff))
        elif abs(diff) > tolerance:
            discrepancies.append(Discrepancy(oid, "订单金额与网关金额不一致(可能部分豁免/退款)", o_amt, g_amt, diff))

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["order_id", "issue", "order_amount", "gateway_amount", "diff"])
        for d in discrepancies:
            writer.writerow([d.order_id, d.issue, f"{d.order_amount:.2f}", f"{d.gateway_net:.2f}", f"{d.diff:.2f}"])

    out_md.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# 跨境订单与支付网关自动对账差异报告",
        "",
        f"- 店铺订单数：**{len(orders)}** | 支付网关流水单数：**{len(gateway)}**",
        f"- 检出异常差异笔数：**{len(discrepancies)}**",
        "",
        "| 订单号 | 异常类型 | 店铺金额 | 网关金额 | 差额 |",
        "| :--- | :--- | ---: | ---: | ---: |",
    ]
    for d in discrepancies:
        lines.append(f"| `{d.order_id}` | {d.issue} | {d.order_amount:.2f} | {d.gateway_net:.2f} | {d.diff:.2f} |")
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return discrepancies


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    parser = argparse.ArgumentParser(description="E-commerce Order vs Payment Gateway Reconciler")
    parser.add_argument("--orders", type=Path, required=True)
    parser.add_argument("--gateway", type=Path, required=True)
    parser.add_argument("--order-key", default="order_id")
    parser.add_argument("--order-amount-col", default="total_amount")
    parser.add_argument("--gateway-key", default="order_id")
    parser.add_argument("--gateway-amount-col", default="gross_amount")
    parser.add_argument("--tolerance", type=float, default=0.05)
    parser.add_argument("--out-csv", type=Path, default=Path("reconcile_diff.csv"))
    parser.add_argument("--out-md", type=Path, default=Path("reconcile_report.md"))
    args = parser.parse_args()
    diffs = reconcile_csv(
        args.orders,
        args.gateway,
        args.out_csv,
        args.out_md,
        order_key=args.order_key,
        order_amount_col=args.order_amount_col,
        gateway_key=args.gateway_key,
        gateway_amount_col=args.gateway_amount_col,
        tolerance=args.tolerance,
    )
    print(f"Reconciliation done. Found {len(diffs)} discrepancies -> {args.out_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
