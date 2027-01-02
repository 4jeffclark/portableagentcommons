"""Rebuild canonical CSV tables from E*TRADE raw exports."""

from __future__ import annotations

import csv
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pc_lib.analytics import total_market_value
from pc_lib.canonical import (
    ACCOUNT_HISTORY_FIELDS,
    ACCOUNTS_FIELDS,
    BALANCES_FIELDS,
    CASH_FIELDS,
    INGESTION_MANIFEST_FIELDS,
    ORDER_DEDUP_KEYS,
    ORDERS_FIELDS,
    POSITION_LOT_LEVEL_FIELDS,
    ROW_TYPE_LOT_DETAIL,
    ROW_TYPE_POSITION_SUMMARY,
    ResolvedLayout,
    ensure_account_id,
    is_lot_detail_position_raw,
    is_position_summary_row,
    is_valid_ticker_symbol,
    iso_date_acquired,
    parse_float,
    write_canonical_csv,
)
from pc_lib.derived_cash import rebuild_derived_cash_tables
from pc_lib.etrade_ingest import (
    RAW_SUBFOLDERS,
    full_file_sha256,
    masked_account_from_label,
    original_filename_from_stored,
    parse_export_title,
    parse_generated_at,
)
from pc_lib.validation import parse_reported_total, portfolio_cash_on_deposit


def _read_raw_rows(path: Path) -> tuple[str, list[list[str]]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        lines = list(csv.reader(f))
    if not lines:
        return "", []
    return lines[0][0] if lines[0] else "", lines[1:]


def _account_id_from_portfolio_title(title_line: str) -> str:
    """Extract account id from single-account exports: 'Account 100000004 Positions, ...'."""
    m = re.search(r"Account\s+(\d+)\s+Positions", title_line, re.I)
    return m.group(1) if m else ""


def infer_order_side_from_description(desc: str) -> str:
    if not desc:
        return ""
    m = re.match(r"^(Buy|Sell)\b", desc.strip(), re.I)
    return m.group(1).title() if m else ""


def _parse_order_description(desc: str) -> dict[str, str]:
    side = infer_order_side_from_description(desc)
    position_effect = ""
    quantity = ""
    order_type = ""
    order_price = ""
    m = re.match(
        r"(Buy|Sell)\s+([\d,]+)\s+Shares?\s+@\s+(.+?)\s+(Market|Limit)(?:\s+(?:GTC|EXT|CLO))*\s+to\s+(Open|Close)",
        desc,
        re.I,
    )
    if m:
        side = side or m.group(1).title()
        quantity = m.group(2).replace(",", "")
        order_price = m.group(3).strip()
        if order_price.lower() == "market":
            order_price = "Market"
        order_type = m.group(4).title()
        position_effect = m.group(5).title()
    else:
        m2 = re.match(
            r"(Buy|Sell)\s+([\d,]+)\s+Shares?\s+@\s+(Market|Limit)\s+to\s+(Open|Close)",
            desc,
            re.I,
        )
        if m2:
            side = side or m2.group(1).title()
            quantity = m2.group(2).replace(",", "")
            order_type = m2.group(3).title()
            order_price = "Market"
            position_effect = m2.group(4).title()
    fill_qty = ""
    fill_price = ""
    return {
        "Side": side,
        "PositionEffect": position_effect,
        "Quantity": quantity,
        "OrderType": order_type,
        "OrderPrice": order_price,
        "FillQuantity": fill_qty,
        "FillPrice": fill_price,
    }


def _parse_fill(fill: str, desc: str) -> tuple[str, str, str]:
    if fill and fill != "--":
        m = re.match(r"([\d,]+)\s+@\s+([\d.]+)", fill)
        if m:
            return fill, m.group(1).replace(",", ""), m.group(2)
    m = re.search(r"([\d,]+)\s+@\s+([\d.]+)", desc)
    if m:
        return f"{m.group(1)} @ {m.group(2)}", m.group(1).replace(",", ""), m.group(2)
    return fill or "--", "", ""


def _parse_orders_file(path: Path, source_hash: str, stored_path: str) -> list[dict[str, str]]:
    title, rows = _read_raw_rows(path)
    if len(rows) < 2:
        return []
    exported_at, tz = parse_export_title(title)
    header = rows[0]
    idx = {name.strip('"'): i for i, name in enumerate(header)}
    out: list[dict[str, str]] = []
    for row in rows[1:]:
        if not row or not any(cell.strip() for cell in row):
            continue
        symbol = row[idx.get("Symbol", 0)].strip()
        if not symbol:
            continue
        account_id = row[idx.get("Account", 6 if len(row) > 6 else -1)].strip()
        desc = row[idx.get("Description", 3)].strip()
        status = row[idx.get("Status", 1)].strip()
        fill_raw = row[idx.get("Fill", 2)].strip()
        market = row[idx.get("Market", 4)].strip()
        time_raw = row[idx.get("Time", 5)].strip()
        parsed = _parse_order_description(desc)
        fill, fill_qty, fill_price = _parse_fill(fill_raw, desc)
        date_part = ""
        if time_raw:
            try:
                dt = datetime.strptime(time_raw.strip(), "%m/%d/%Y, %I:%M:%S %p")
                date_part = dt.strftime("%Y-%m-%d")
                time_norm = dt.strftime("%Y-%m-%d %H:%M:%S")
            except ValueError:
                time_norm = time_raw
        else:
            time_norm = ""
        out.append(
            {
                "SourceHash": source_hash,
                "RawStoredPath": stored_path,
                "ExportedAtLocal": exported_at,
                "ExportedAtTimeZone": tz,
                "AccountId": account_id,
                "MaskedAccount": "",
                "AccountLabel": "",
                "Symbol": symbol,
                "Status": status,
                "Side": parsed["Side"],
                "PositionEffect": parsed["PositionEffect"],
                "Quantity": parsed["Quantity"],
                "OrderType": parsed["OrderType"],
                "OrderPrice": parsed["OrderPrice"],
                "Fill": fill,
                "FillQuantity": fill_qty,
                "FillPrice": fill_price,
                "Market": market,
                "Time": time_norm,
                "Date": date_part,
                "Description": desc,
            }
        )
    return out


def _merge_orders(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    keyed: dict[tuple[str, ...], dict[str, str]] = {}
    for row in rows:
        key = tuple(row.get(k, "") for k in ORDER_DEDUP_KEYS)
        existing = keyed.get(key)
        if not existing or row.get("ExportedAtLocal", "") >= existing.get("ExportedAtLocal", ""):
            keyed[key] = row
    return list(keyed.values())


def _parse_balances_file(path: Path, source_hash: str, stored_path: str) -> tuple[list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    title, rows = _read_raw_rows(path)
    if len(rows) < 2:
        return [], [], []
    exported_at, tz = parse_export_title(title)
    header = rows[0]
    idx = {name: i for i, name in enumerate(header)}
    accounts: list[dict[str, str]] = []
    balances: list[dict[str, str]] = []
    cash: list[dict[str, str]] = []

    def _g(row: list[str], col: str) -> str:
        i = idx.get(col)
        return row[i].strip() if i is not None and i < len(row) else ""

    for row in rows[1:]:
        if not row or not any(cell.strip() for cell in row):
            continue
        account_label = _g(row, "Account")
        if not account_label or account_label.startswith("All Accounts"):
            bal = {
                "AsOfLocal": exported_at,
                "AsOfTimeZone": tz,
                "AccountId": "",
                "MaskedAccount": "",
                "AccountLabel": account_label,
                "AccountType": _g(row, "Account Type") or "--",
                "LiveAccountValue": _g(row, "Live Account Value"),
                "CashAvailToWithdraw": _g(row, "Cash Avail to W/D"),
                "CashBuyingPower": _g(row, "Cash BP"),
                "MarginBuyingPower": _g(row, "Margin BP"),
                "TodaysTradingGain": _g(row, "Today's Trading Gain"),
                "YtdTradingGain": _g(row, "YTD Trading Gain"),
                "NetCalls": _g(row, "Net Calls"),
                "SourceHash": source_hash,
                "RawStoredPath": stored_path,
            }
            balances.append(bal)
            for concept, col in (
                ("CashAvailToWithdraw", "Cash Avail to W/D"),
                ("CashBuyingPower", "Cash BP"),
                ("MarginBuyingPower", "Margin BP"),
            ):
                val = _g(row, col)
                if val and val != "--":
                    cash.append(
                        {
                            "AsOfLocal": exported_at,
                            "AsOfTimeZone": tz,
                            "AccountId": "",
                            "MaskedAccount": "",
                            "AccountLabel": account_label,
                            "CashConcept": concept,
                            "Amount": val,
                            "SourceExportType": "balances",
                            "SourceHash": source_hash,
                            "RawStoredPath": stored_path,
                        }
                    )
            continue

        account_id = ""
        masked = masked_account_from_label(account_label)
        accounts.append(
            {
                "AccountId": account_id,
                "MaskedAccount": masked,
                "AccountLabel": account_label,
                "AccountType": _g(row, "Account Type"),
                "FirstName": _g(row, "First Name"),
                "LastName": _g(row, "Last Name"),
                "SourceExportType": "balances",
                "SourceHash": source_hash,
                "AsOfLocal": exported_at,
                "AsOfTimeZone": tz,
            }
        )
        balances.append(
            {
                "AsOfLocal": exported_at,
                "AsOfTimeZone": tz,
                "AccountId": account_id,
                "MaskedAccount": masked,
                "AccountLabel": account_label,
                "AccountType": _g(row, "Account Type"),
                "LiveAccountValue": _g(row, "Live Account Value"),
                "CashAvailToWithdraw": _g(row, "Cash Avail to W/D"),
                "CashBuyingPower": _g(row, "Cash BP"),
                "MarginBuyingPower": _g(row, "Margin BP"),
                "TodaysTradingGain": _g(row, "Today's Trading Gain"),
                "YtdTradingGain": _g(row, "YTD Trading Gain"),
                "NetCalls": _g(row, "Net Calls"),
                "SourceHash": source_hash,
                "RawStoredPath": stored_path,
            }
        )
        for concept, col in (
            ("CashAvailToWithdraw", "Cash Avail to W/D"),
            ("CashBuyingPower", "Cash BP"),
            ("MarginBuyingPower", "Margin BP"),
        ):
            val = _g(row, col)
            if val and val != "--":
                cash.append(
                    {
                        "AsOfLocal": exported_at,
                        "AsOfTimeZone": tz,
                        "AccountId": account_id,
                        "MaskedAccount": masked,
                        "AccountLabel": account_label,
                        "CashConcept": concept,
                        "Amount": val,
                        "SourceExportType": "balances",
                        "SourceHash": source_hash,
                        "RawStoredPath": stored_path,
                    }
                )
    return accounts, balances, cash


def _parse_account_history_file(path: Path, source_hash: str, stored_path: str) -> list[dict[str, str]]:
    title, rows = _read_raw_rows(path)
    if len(rows) < 2:
        return []
    exported_at, tz = parse_export_title(title)
    account_id = ""
    m = re.match(r"^(\d+)", title.strip())
    if m:
        account_id = m.group(1)
    header = rows[0]
    idx = {name.strip(): i for i, name in enumerate(header)}
    out: list[dict[str, str]] = []
    for row in rows[1:]:
        if not row or not any(cell.strip() for cell in row):
            continue
        dt_raw = row[idx.get("Date / Time", 0)].strip()
        activity_type = row[idx.get("Type", 1)].strip()
        acct = row[idx.get("Account #", 2)].strip() or account_id
        acct_label = row[idx.get("Account Name", 3)].strip()
        desc = row[idx.get("Description", 4)].strip()
        fee = row[idx.get("Fee", 5)].strip().replace("$", "")
        comm = row[idx.get("Comm", 6)].strip().replace("$", "")
        amount = row[idx.get("Amount", 7)].strip().replace("$", "").replace(",", "")
        try:
            dt = datetime.strptime(dt_raw.strip(), "%m/%d/%Y %I:%M:%S %p")
            activity_dt = dt.strftime("%Y-%m-%d %H:%M:%S")
            activity_date = dt.strftime("%Y-%m-%d")
        except ValueError:
            activity_dt = dt_raw.strip()
            activity_date = dt_raw.strip()[:10]
        sym = ""
        sm = re.search(r"of\s+([A-Z0-9.]+)\s+@", desc)
        if sm:
            sym = sm.group(1)
        qty = ""
        qm = re.search(r"(\d+)\s+of\s+", desc)
        if qm:
            qty = qm.group(1)
        price = ""
        pm = re.search(r"@\s*\$?([\d.]+)", desc)
        if pm:
            price = pm.group(1)
        order_num = ""
        om = re.search(r"Order #\s*(\d+)", desc)
        if om:
            order_num = om.group(1)
        out.append(
            {
                "SourceHash": source_hash,
                "RawStoredPath": stored_path,
                "ExportedAtLocal": exported_at,
                "ExportedAtTimeZone": tz,
                "ActivityDateTime": activity_dt,
                "ActivityDate": activity_date,
                "ActivityType": activity_type,
                "AccountId": acct,
                "MaskedAccount": masked_account_from_label(acct_label),
                "AccountLabel": acct_label,
                "Description": desc,
                "Symbol": sym,
                "Quantity": qty,
                "Price": price,
                "OrderNumber": order_num,
                "Fee": fee if fee != "--" else "0.00",
                "Commission": comm if comm != "--" else "0.00",
                "Amount": amount,
                "CashActivityClass": "Trade" if activity_type in ("Bought", "Sold") else "Other",
                "IsTradeCashEffect": "true" if activity_type in ("Bought", "Sold") else "false",
                "IsEconomicCashFlow": "true",
                "IsSweep": "false",
                "IsTransfer": "false",
                "IsDividendOrInterest": "true" if activity_type in ("Dividend", "Interest") else "false",
            }
        )
    return out


def _merge_history(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    keyed: dict[tuple[str, ...], dict[str, str]] = {}
    for row in rows:
        key = (
            row.get("AccountId", ""),
            row.get("ActivityDateTime", ""),
            row.get("ActivityType", ""),
            row.get("Description", ""),
            row.get("Amount", ""),
            row.get("Fee", ""),
            row.get("Commission", ""),
        )
        existing = keyed.get(key)
        if not existing or row.get("ExportedAtLocal", "") >= existing.get("ExportedAtLocal", ""):
            keyed[key] = row
    return list(keyed.values())


_SKIP_HOLDING_SYMBOLS = frozenset(
    {
        "CASH",
        "TOTAL",
        "TOTALS",
        "MARGIN DEBIT",
        "MARGIN CREDIT",
        "PORTFOLIO ANALYSIS",
        "ACCOUNT",
        "--",
    }
)
_DATE_CELL_RE = re.compile(r"^\d{1,2}/\d{1,2}/\d{2,4}$")
_CASH_ON_DEPOSIT_RE = re.compile(r"Cash on Deposit:\s*\$?\s*([0-9,.\-()]+)", re.I)


def _cell(row: list[str], idx: dict[str, int], *names: str) -> str:
    for name in names:
        i = idx.get(name)
        if i is None:
            i = idx.get(name.lower())
        if i is not None and i < len(row):
            return (row[i] or "").strip()
    return ""


def _header_idx(row: list[str]) -> dict[str, int]:
    idx: dict[str, int] = {}
    for i, name in enumerate(row):
        key = (name or "").strip().strip('"')
        if not key:
            continue
        idx[key] = i
        idx[key.lower()] = i
    return idx


def _is_holdings_header(row: list[str]) -> bool:
    cells = [(c or "").strip().lower() for c in row]
    if not cells or cells[0] != "symbol":
        return False
    joined = " ".join(cells)
    return "last price" in joined and "value" in joined


def _is_account_summary_header(row: list[str]) -> bool:
    cells = [(c or "").strip().lower() for c in row]
    if not cells or cells[0] != "account":
        return False
    joined = " ".join(cells)
    return "net account value" in joined or "account value" in joined or "cash purchasing power" in joined


def _is_view_summary_all_positions(title: str, rows: list[list[str]]) -> bool:
    title_l = (title or "").strip().lower()
    if title_l == "account summary" or "view summary" in title_l:
        return True
    for row in rows[:25]:
        joined = ",".join(row).lower()
        if "view summary" in joined or "all positions" in joined:
            return True
        if _is_holdings_header(row):
            return True
    return False


def _asof_from_rows(title: str, rows: list[list[str]]) -> tuple[str, str]:
    exported_at, tz = parse_export_title(title)
    if exported_at:
        return exported_at, tz
    for row in reversed(rows):
        text = ",".join(row)
        generated, gen_tz = parse_generated_at(text)
        if generated:
            return generated, gen_tz or tz
    return exported_at, tz


def _qty_display(qty: str) -> str:
    raw = (qty or "").replace(",", "").strip()
    try:
        val = float(raw)
        if val == int(val):
            return str(int(val))
        return raw
    except ValueError:
        return qty or ""


def _is_lot_subrow_symbol(symbol: str) -> bool:
    s = (symbol or "").strip()
    if not s:
        return True
    if _DATE_CELL_RE.match(s):
        return True
    if re.match(r"^\d+(\.\d+)?$", s):
        return True
    return False


def _is_money_cell(value: str) -> bool:
    t = (value or "").strip().replace("$", "").replace(",", "")
    t = t.replace("(", "-").replace(")", "").strip()
    if not t or t in {"--", ".", "-"}:
        return False
    try:
        float(t)
        return True
    except ValueError:
        return False


def _usable_nonzero_cash_amount(value: str) -> bool:
    if not _is_money_cell(value):
        return False
    return parse_float(value) != 0.0


def _cash_amount_from_row(row: list[str], holdings_idx: dict[str, int] | None) -> str:
    if holdings_idx:
        value = _cell(row, holdings_idx, "Value $", "Value")
        if _is_money_cell(value):
            return value
    for cell in reversed(row):
        if _is_money_cell(cell or ""):
            return (cell or "").strip()
    return ""


def _followed_by_total_or_footer(rows: list[list[str]], j: int) -> bool:
    k = j + 1
    while k < len(rows) and not any((c or "").strip() for c in rows[k]):
        k += 1
    if k >= len(rows):
        return True
    first = (rows[k][0] or "").strip().upper()
    joined = ",".join(rows[k]).upper()
    return first in {"TOTAL", "TOTALS"} or first.startswith("GENERATED") or "GENERATED AT" in joined


def _is_cash_continuation_row(
    row: list[str],
    holdings_idx: dict[str, int] | None,
    first: str,
) -> bool:
    first_u = (first or "").strip().upper()
    if first_u in {"TOTAL", "TOTALS", "CASH"} or first_u.startswith("GENERATED"):
        return False
    if is_valid_ticker_symbol(first_u):
        return False
    if _DATE_CELL_RE.match((first or "").strip()):
        return False
    if holdings_idx:
        last_price = _cell(row, holdings_idx, "Last Price $", "Last Price")
        if _DATE_CELL_RE.match(last_price):
            return False
        qty = _cell(row, holdings_idx, "Quantity", "Qty", "Qty #")
        if qty and parse_float(qty) and not _cash_amount_from_row(row, holdings_idx):
            return False
    return bool(_cash_amount_from_row(row, holdings_idx))


def _resolve_view_summary_cash_amount(
    rows: list[list[str]],
    i: int,
    holdings_idx: dict[str, int] | None,
    value_on_cash_row: str,
) -> tuple[str, int | None]:
    """Support single-line CASH and two-line CASH + next-line amount before TOTAL."""
    if _usable_nonzero_cash_amount(value_on_cash_row):
        return value_on_cash_row, None
    j = i + 1
    while j < len(rows) and not any((c or "").strip() for c in rows[j]):
        j += 1
    if j < len(rows):
        nxt = rows[j]
        first = (nxt[0] or "").strip()
        if _is_cash_continuation_row(nxt, holdings_idx, first) and _followed_by_total_or_footer(rows, j):
            amount = _cash_amount_from_row(nxt, holdings_idx)
            return amount, j
    if _is_money_cell(value_on_cash_row):
        return value_on_cash_row, None
    return "", None


def _append_portfolio_cash(
    cash: list[dict[str, str]],
    *,
    amount: str,
    exported_at: str,
    tz: str,
    account_id: str,
    masked: str,
    label: str,
    source_hash: str,
    stored_path: str,
) -> None:
    cleaned = (amount or "0.00").replace("$", "").replace(",", "").strip() or "0.00"
    cash.append(
        ensure_account_id(
            {
                "AsOfLocal": exported_at,
                "AsOfTimeZone": tz,
                "AccountId": account_id,
                "MaskedAccount": masked,
                "AccountLabel": label,
                "CashConcept": "PortfolioCashOnDeposit",
                "Amount": cleaned,
                "SourceExportType": "portfolio_view_summary",
                "SourceHash": source_hash,
                "RawStoredPath": stored_path,
            }
        )
    )


def _position_row(
    *,
    source_hash: str,
    stored_path: str,
    exported_at: str,
    tz: str,
    account_id: str,
    masked: str,
    label: str,
    position_raw: str,
    row_type: str,
    symbol: str,
    quantity: str,
    lot_count: str = "",
    date_acquired: str = "",
    term: str = "",
    cost_basis: str = "",
    ul_price: str = "",
    ul_change: str = "",
    mark: str = "",
    mark_change: str = "",
    net_cost_basis: str = "",
    todays_net_gain: str = "",
    open_net_gain: str = "",
    market_value: str = "",
    bid: str = "",
    ask: str = "",
    earnings_date: str = "",
) -> dict[str, str]:
    row = {
        "SourceHash": source_hash,
        "RawStoredPath": stored_path,
        "AsOfLocal": exported_at,
        "AsOfTimeZone": tz,
        "AccountId": account_id,
        "MaskedAccount": masked,
        "AccountLabel": label,
        "PositionRaw": position_raw,
        "RowType": row_type,
        "Symbol": symbol,
        "Quantity": quantity,
        "LotCount": lot_count,
        "DateAcquired": iso_date_acquired(date_acquired),
        "Term": term,
        "CostBasis": cost_basis,
        "ULPrice": ul_price,
        "ULChange": ul_change,
        "Mark": mark,
        "MarkChange": mark_change,
        "NetCostBasis": net_cost_basis,
        "TodaysNetGain": todays_net_gain,
        "OpenNetGain": open_net_gain,
        "MarketValue": market_value,
        "Bid": bid,
        "Ask": ask,
        "EarningsDate": earnings_date,
    }
    return ensure_account_id(row)


def _parse_view_summary_all_positions(
    title: str,
    rows: list[list[str]],
    source_hash: str,
    stored_path: str,
) -> dict[str, Any]:
    exported_at, tz = _asof_from_rows(title, rows)
    accounts: list[dict[str, str]] = []
    cash: list[dict[str, str]] = []
    positions: list[dict[str, str]] = []
    reported_total: float | None = None
    current_label = ""
    current_masked = ""
    current_account_id = ""
    parent_symbol = ""
    holdings_idx: dict[str, int] | None = None
    account_idx: dict[str, int] | None = None
    skip_indices: set[int] = set()

    for i, row in enumerate(rows):
        if i in skip_indices:
            continue
        if not row or not any((c or "").strip() for c in row):
            continue
        first = (row[0] or "").strip()
        joined = ",".join(row)

        generated, gen_tz = parse_generated_at(joined)
        if generated:
            if not exported_at:
                exported_at, tz = generated, gen_tz or tz
            continue

        if _is_account_summary_header(row):
            account_idx = _header_idx(row)
            holdings_idx = None
            continue
        if first.lower() == "view summary - all positions" or first.lower().startswith("view summary"):
            account_idx = None
            continue
        if first.lower().startswith("filters applied"):
            continue
        if _is_holdings_header(row):
            holdings_idx = _header_idx(row)
            account_idx = None
            continue

        if account_idx is not None and first.lower() not in {"account", "view summary - all positions"}:
            label = _cell(row, account_idx, "Account")
            if not label or label.lower() in {"account", "all accounts"}:
                continue
            current_label = label
            current_masked = masked_account_from_label(label)
            current_account_id = ""
            acct = ensure_account_id(
                {
                    "AccountId": current_account_id,
                    "MaskedAccount": current_masked,
                    "AccountLabel": label,
                    "AccountType": _cell(row, account_idx, "Account Type") or "--",
                    "FirstName": "",
                    "LastName": "",
                    "SourceExportType": "portfolio_view_summary",
                    "SourceHash": source_hash,
                    "AsOfLocal": exported_at,
                    "AsOfTimeZone": tz,
                }
            )
            current_account_id = acct.get("AccountId", "")
            accounts.append(acct)
            for concept, col in (
                ("CashAvailToWithdraw", "Available For Withdrawal"),
                ("CashBuyingPower", "Cash Purchasing Power"),
            ):
                val = _cell(row, account_idx, col)
                if val and val not in {"--", ""}:
                    cash.append(
                        ensure_account_id(
                            {
                                "AsOfLocal": exported_at,
                                "AsOfTimeZone": tz,
                                "AccountId": current_account_id,
                                "MaskedAccount": current_masked,
                                "AccountLabel": label,
                                "CashConcept": concept,
                                "Amount": val.replace("$", "").replace(",", ""),
                                "SourceExportType": "portfolio_view_summary",
                                "SourceHash": source_hash,
                                "RawStoredPath": stored_path,
                            }
                        )
                    )
            continue

        if holdings_idx is None:
            continue

        symbol = _cell(row, holdings_idx, "Symbol")
        last_price = _cell(row, holdings_idx, "Last Price $", "Last Price")
        qty = _cell(row, holdings_idx, "Quantity", "Qty", "Qty #")
        price_paid = _cell(row, holdings_idx, "Price Paid $", "Price Paid")
        days_gain = _cell(row, holdings_idx, "Day's Gain $", "Days Gain $", "Day's Gain")
        total_gain = _cell(row, holdings_idx, "Total Gain $", "Total Gain")
        value = _cell(row, holdings_idx, "Value $", "Value")
        change = _cell(row, holdings_idx, "Change $", "Change")
        change_pct = _cell(row, holdings_idx, "Change %")

        sym_u = symbol.strip().upper()
        if sym_u == "CASH":
            amount, extra_idx = _resolve_view_summary_cash_amount(rows, i, holdings_idx, value)
            if extra_idx is not None:
                skip_indices.add(extra_idx)
            _append_portfolio_cash(
                cash,
                amount=amount,
                exported_at=exported_at,
                tz=tz,
                account_id=current_account_id,
                masked=current_masked,
                label=current_label,
                source_hash=source_hash,
                stored_path=stored_path,
            )
            continue
        if sym_u in {"TOTAL", "TOTALS"}:
            reported_total = parse_reported_total(value)
            continue
        if sym_u in _SKIP_HOLDING_SYMBOLS:
            continue
        if first.lower().startswith("security type"):
            continue

        if _is_lot_subrow_symbol(symbol) and parent_symbol:
            date_acquired = symbol if _DATE_CELL_RE.match(symbol.strip()) else ""
            if not date_acquired and _DATE_CELL_RE.match(last_price):
                date_acquired = last_price
                last_price = ""
            lot_qty = qty if qty else (symbol if re.match(r"^\d+(\.\d+)?$", symbol.strip()) else "")
            positions.append(
                _position_row(
                    source_hash=source_hash,
                    stored_path=stored_path,
                    exported_at=exported_at,
                    tz=tz,
                    account_id=current_account_id,
                    masked=current_masked,
                    label=current_label,
                    position_raw=f"{lot_qty}  {date_acquired}".strip(),
                    row_type=ROW_TYPE_LOT_DETAIL,
                    symbol=parent_symbol,
                    quantity=lot_qty,
                    date_acquired=date_acquired,
                    cost_basis=price_paid,
                    mark=last_price,
                    ul_price=last_price,
                    ul_change=change,
                    mark_change=change_pct,
                    todays_net_gain=days_gain,
                    open_net_gain=total_gain,
                    market_value=value,
                )
            )
            continue

        if not is_valid_ticker_symbol(sym_u):
            continue

        parent_symbol = sym_u
        qty_disp = _qty_display(qty)
        position_raw = f"{parent_symbol} +{qty_disp} Shares" if qty_disp else f"{parent_symbol} Shares"
        positions.append(
            _position_row(
                source_hash=source_hash,
                stored_path=stored_path,
                exported_at=exported_at,
                tz=tz,
                account_id=current_account_id,
                masked=current_masked,
                label=current_label,
                position_raw=position_raw,
                row_type=ROW_TYPE_POSITION_SUMMARY,
                symbol=parent_symbol,
                quantity=qty,
                cost_basis=price_paid,
                mark=last_price,
                ul_price=last_price,
                ul_change=change,
                mark_change=change_pct,
                todays_net_gain=days_gain,
                open_net_gain=total_gain,
                market_value=value,
            )
        )

    return {
        "positions": positions,
        "accounts": accounts,
        "cash": cash,
        "reportedTotalMarketValue": reported_total,
        "asOfLocal": exported_at,
        "asOfTimeZone": tz,
    }


def _parse_legacy_portfolio(
    title: str,
    rows: list[list[str]],
    source_hash: str,
    stored_path: str,
) -> dict[str, Any]:
    exported_at, tz = _asof_from_rows(title, rows)
    out: list[dict[str, str]] = []
    cash: list[dict[str, str]] = []
    accounts: list[dict[str, str]] = []
    current_account_id = _account_id_from_portfolio_title(title)
    current_masked = ""
    current_label = ""
    current_symbol = ""
    if len(rows) < 2:
        return {
            "positions": [],
            "accounts": [],
            "cash": [],
            "reportedTotalMarketValue": None,
            "asOfLocal": exported_at,
            "asOfTimeZone": tz,
        }
    for row in rows[1:]:
        if not row:
            continue
        raw_position = row[0] if row else ""
        position_raw = raw_position.strip()
        if not position_raw:
            continue
        cash_m = _CASH_ON_DEPOSIT_RE.search(position_raw)
        if cash_m:
            cash.append(
                ensure_account_id(
                    {
                        "AsOfLocal": exported_at,
                        "AsOfTimeZone": tz,
                        "AccountId": current_account_id,
                        "MaskedAccount": current_masked,
                        "AccountLabel": current_label,
                        "CashConcept": "PortfolioCashOnDeposit",
                        "Amount": cash_m.group(1).replace(",", ""),
                        "SourceExportType": "portfolio_lot_level",
                        "SourceHash": source_hash,
                        "RawStoredPath": stored_path,
                    }
                )
            )
            continue
        if raw_position.startswith("    ") or raw_position.startswith("\t"):
            stripped = position_raw.strip()
            if is_lot_detail_position_raw(stripped):
                qty = row[1].strip() if len(row) > 1 else stripped.split()[0]
                date_acquired = row[2].strip() if len(row) > 2 else ""
                dm = re.search(r"(\d{2}/\d{2}/\d{4})", stripped)
                if dm and not date_acquired:
                    date_acquired = dm.group(1)
                out.append(
                    _position_row(
                        source_hash=source_hash,
                        stored_path=stored_path,
                        exported_at=exported_at,
                        tz=tz,
                        account_id=current_account_id,
                        masked=current_masked,
                        label=current_label,
                        position_raw=stripped,
                        row_type=ROW_TYPE_LOT_DETAIL,
                        symbol=current_symbol,
                        quantity=qty,
                        date_acquired=date_acquired,
                        term=row[3].strip() if len(row) > 3 else "",
                        cost_basis=row[4].strip() if len(row) > 4 else "",
                        ul_price=row[5].strip() if len(row) > 5 else "",
                        ul_change=row[6].strip() if len(row) > 6 else "",
                        mark=row[7].strip() if len(row) > 7 else "",
                        mark_change=row[8].strip() if len(row) > 8 else "",
                        net_cost_basis=row[9].strip() if len(row) > 9 else "",
                        todays_net_gain=row[10].strip() if len(row) > 10 else "",
                        open_net_gain=row[11].strip() if len(row) > 11 else "",
                        market_value=row[12].strip() if len(row) > 12 else "",
                        bid=row[13].strip() if len(row) > 13 else "",
                        ask=row[14].strip() if len(row) > 14 else "",
                        earnings_date=row[15].strip() if len(row) > 15 else "",
                    )
                )
                continue
            if not is_position_summary_row({"PositionRaw": stripped}):
                continue
            sym = ""
            sm = re.match(r"^([A-Z0-9._-]+)\s+\+", stripped)
            if sm:
                sym = sm.group(1).upper()
            current_symbol = sym
            qty = row[1].strip() if len(row) > 1 else ""
            lot_m = re.search(r"\((\d+) lot", position_raw)
            out.append(
                _position_row(
                    source_hash=source_hash,
                    stored_path=stored_path,
                    exported_at=exported_at,
                    tz=tz,
                    account_id=current_account_id,
                    masked=current_masked,
                    label=current_label,
                    position_raw=stripped,
                    row_type=ROW_TYPE_POSITION_SUMMARY,
                    symbol=sym,
                    quantity=qty,
                    lot_count=lot_m.group(1) if lot_m else "",
                    date_acquired=row[2].strip() if len(row) > 2 else "",
                    term=row[3].strip() if len(row) > 3 else "",
                    cost_basis=row[4].strip() if len(row) > 4 else "",
                    ul_price=row[5].strip() if len(row) > 5 else "",
                    ul_change=row[6].strip() if len(row) > 6 else "",
                    mark=row[7].strip() if len(row) > 7 else "",
                    mark_change=row[8].strip() if len(row) > 8 else "",
                    net_cost_basis=row[9].strip() if len(row) > 9 else "",
                    todays_net_gain=row[10].strip() if len(row) > 10 else "",
                    open_net_gain=row[11].strip() if len(row) > 11 else "",
                    market_value=row[12].strip() if len(row) > 12 else "",
                    bid=row[13].strip() if len(row) > 13 else "",
                    ask=row[14].strip() if len(row) > 14 else "",
                    earnings_date=row[15].strip() if len(row) > 15 else "",
                )
            )
            continue
        if "Shares" not in position_raw and "Share" not in position_raw:
            current_label = position_raw
            current_masked = masked_account_from_label(position_raw)
            if not current_account_id:
                current_account_id = ""
            if current_label and current_label.upper() not in _SKIP_HOLDING_SYMBOLS:
                acct = ensure_account_id(
                    {
                        "AccountId": current_account_id,
                        "MaskedAccount": current_masked,
                        "AccountLabel": current_label,
                        "AccountType": "--",
                        "FirstName": "",
                        "LastName": "",
                        "SourceExportType": "portfolio_lot_level",
                        "SourceHash": source_hash,
                        "AsOfLocal": exported_at,
                        "AsOfTimeZone": tz,
                    }
                )
                current_account_id = acct.get("AccountId", "") or current_account_id
                if acct.get("AccountLabel"):
                    accounts.append(acct)
    return {
        "positions": out,
        "accounts": accounts,
        "cash": cash,
        "reportedTotalMarketValue": None,
        "asOfLocal": exported_at,
        "asOfTimeZone": tz,
    }


def parse_portfolio_export(path: Path, source_hash: str, stored_path: str) -> dict[str, Any]:
    """Parse a portfolio/positions export (legacy lot-level or View Summary - All Positions)."""
    title, rows = _read_raw_rows(path)
    if _is_view_summary_all_positions(title, rows):
        return _parse_view_summary_all_positions(title, rows, source_hash, stored_path)
    return _parse_legacy_portfolio(title, rows, source_hash, stored_path)


def _parse_portfolio_file(path: Path, source_hash: str, stored_path: str) -> list[dict[str, str]]:
    return parse_portfolio_export(path, source_hash, stored_path)["positions"]


def _stored_path_for_file(layout: ResolvedLayout, subfolder: str, filename: str) -> str:
    if layout.name == "standard":
        return f"data/raw/etrade/{subfolder}/{filename}".replace("\\", "/")
    return f"raw/etrade/{subfolder}/{filename}".replace("\\", "/")


def _date_range(rows: list[dict[str, str]], col: str) -> tuple[str, str]:
    vals = sorted(r.get(col, "")[:10] for r in rows if r.get(col))
    return (vals[0], vals[-1]) if vals else ("", "")


def rebuild_canonical(
    datastore: Path,
    layout: ResolvedLayout,
    max_file_bytes: int = 0,
) -> dict[str, Any]:
    """Rebuild canonical tables from all raw E*TRADE exports."""
    rebuilt_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    canon = layout.canonical
    canon.mkdir(parents=True, exist_ok=True)

    all_orders: list[dict[str, str]] = []
    all_history: list[dict[str, str]] = []
    all_accounts: dict[str, dict[str, str]] = {}
    all_balances: list[dict[str, str]] = []
    all_cash: list[dict[str, str]] = []
    all_positions: list[dict[str, str]] = []
    manifest_rows: list[dict[str, str]] = []
    zero_row_raw_paths: list[str] = []
    reported_totals: list[tuple[str, float, float]] = []
    validation_issues: list[str] = []

    for sub in RAW_SUBFOLDERS:
        folder = layout.raw_etrade / sub
        if not folder.is_dir():
            continue
        export_type = sub if sub != "portfolio_lot_level" else "portfolio_lot_level"
        for path in sorted(folder.iterdir()):
            if not path.is_file():
                continue
            source_hash = full_file_sha256(path)
            stored = _stored_path_for_file(layout, sub, path.name)
            title, _ = _read_raw_rows(path)
            exported_at, tz = parse_export_title(title)
            row_count = ""
            min_date = ""
            max_date = ""
            portfolio_parsed: dict[str, Any] | None = None

            if sub == "orders":
                parsed = _parse_orders_file(path, source_hash, stored)
                all_orders.extend(parsed)
                row_count = str(len(parsed))
                min_date, max_date = _date_range(parsed, "Date")
            elif sub == "account_history":
                parsed = _parse_account_history_file(path, source_hash, stored)
                all_history.extend(parsed)
                row_count = str(len(parsed))
                min_date, max_date = _date_range(parsed, "ActivityDate")
            elif sub == "balances":
                accounts, balances, cash = _parse_balances_file(path, source_hash, stored)
                for acct in accounts:
                    ensure_account_id(acct)
                    key = acct.get("AccountId") or acct.get("AccountLabel", path.name)
                    all_accounts[key] = acct
                for row in balances:
                    ensure_account_id(row)
                for row in cash:
                    ensure_account_id(row)
                all_balances.extend(balances)
                all_cash.extend(cash)
                row_count = str(len(balances))
            elif sub == "portfolio_lot_level":
                portfolio_parsed = parse_portfolio_export(path, source_hash, stored)
                pos_rows = portfolio_parsed["positions"]
                all_positions.extend(pos_rows)
                for acct in portfolio_parsed["accounts"]:
                    ensure_account_id(acct)
                    key = acct.get("AccountId") or acct.get("MaskedAccount") or acct.get("AccountLabel", path.name)
                    all_accounts[key] = acct
                for row in portfolio_parsed["cash"]:
                    ensure_account_id(row)
                all_cash.extend(portfolio_parsed["cash"])
                row_count = str(len(pos_rows))
                min_date, max_date = _date_range(pos_rows, "AsOfLocal")
                if portfolio_parsed.get("asOfLocal") and not min_date:
                    min_date = portfolio_parsed["asOfLocal"][:10]
                    max_date = min_date
                positions_mv = total_market_value(pos_rows)
                cash_deposit = portfolio_cash_on_deposit(portfolio_parsed["cash"])
                computed_nav = positions_mv + cash_deposit
                reported = portfolio_parsed.get("reportedTotalMarketValue")
                if reported is not None:
                    reported_totals.append((stored, computed_nav, float(reported)))

            if row_count == "0":
                zero_row_raw_paths.append(stored)
            if not exported_at and portfolio_parsed:
                exported_at = portfolio_parsed.get("asOfLocal") or exported_at
                tz = portfolio_parsed.get("asOfTimeZone") or tz

            manifest_rows.append(
                {
                    "ExportType": export_type.replace("portfolio_lot_level", "portfolio_lot_level"),
                    "SourceHash": source_hash,
                    "RawStoredPath": stored,
                    "OriginalFileName": original_filename_from_stored(path),
                    "ExportTitle": title,
                    "ExportedAtLocal": exported_at,
                    "ExportedAtTimeZone": tz,
                    "RowCount": row_count,
                    "MinDate": min_date,
                    "MaxDate": max_date,
                    "RebuiltAtLocal": rebuilt_at,
                }
            )

    merged_orders = _merge_orders(all_orders)
    merged_history = _merge_history(all_history)

    label_to_account: dict[str, str] = {}
    id_to_label: dict[str, dict[str, str]] = {}
    for row in merged_history:
        aid = row.get("AccountId", "")
        label = row.get("AccountLabel", "")
        if aid and label:
            label_to_account[label] = aid
            id_to_label[aid] = {
                "MaskedAccount": row.get("MaskedAccount", ""),
                "AccountLabel": label,
            }
    for row in merged_orders:
        aid = row.get("AccountId", "")
        if aid and aid not in id_to_label:
            id_to_label[aid] = {"MaskedAccount": "", "AccountLabel": ""}

    for row in merged_orders:
        meta = id_to_label.get(row.get("AccountId", ""), {})
        row["MaskedAccount"] = meta.get("MaskedAccount", row.get("MaskedAccount", ""))
        row["AccountLabel"] = meta.get("AccountLabel", row.get("AccountLabel", ""))

    for acct_id, acct in list(all_accounts.items()):
        if not acct_id and acct.get("AccountLabel") in label_to_account:
            new_id = label_to_account[acct["AccountLabel"]]
            all_accounts[new_id] = {**acct, "AccountId": new_id}
            del all_accounts[acct_id]
    for acct in all_accounts.values():
        label = acct.get("AccountLabel", "")
        if not acct.get("AccountId") and label in label_to_account:
            acct["AccountId"] = label_to_account[label]
        meta = id_to_label.get(acct.get("AccountId", ""), {})
        if meta.get("MaskedAccount"):
            acct["MaskedAccount"] = meta["MaskedAccount"]

    for row in all_balances:
        if not row.get("AccountId") and row.get("AccountLabel") in label_to_account:
            row["AccountId"] = label_to_account[row["AccountLabel"]]
            meta = id_to_label.get(row["AccountId"], {})
            row["MaskedAccount"] = meta.get("MaskedAccount", masked_account_from_label(row["AccountLabel"]))
    for row in all_cash:
        if not row.get("AccountId") and row.get("AccountLabel") in label_to_account:
            row["AccountId"] = label_to_account[row["AccountLabel"]]
            meta = id_to_label.get(row["AccountId"], {})
            row["MaskedAccount"] = meta.get("MaskedAccount", masked_account_from_label(row["AccountLabel"]))
    for acct in all_accounts.values():
        aid = acct.get("AccountId", "")
        if aid and aid not in id_to_label:
            id_to_label[aid] = {
                "MaskedAccount": acct.get("MaskedAccount", ""),
                "AccountLabel": acct.get("AccountLabel", ""),
            }

    for row in all_positions:
        if not row.get("AccountId") and row.get("AccountLabel") in label_to_account:
            row["AccountId"] = label_to_account[row["AccountLabel"]]
        aid = row.get("AccountId", "")
        if aid:
            meta = id_to_label.get(aid, {})
            if not row.get("AccountLabel"):
                row["AccountLabel"] = meta.get("AccountLabel", "")
            if not row.get("MaskedAccount"):
                row["MaskedAccount"] = meta.get("MaskedAccount", "")
            if not row.get("AccountLabel") or not row.get("MaskedAccount"):
                acct = all_accounts.get(aid) or next(
                    (a for a in all_accounts.values() if a.get("AccountId") == aid),
                    None,
                )
                if acct:
                    row["AccountLabel"] = row.get("AccountLabel") or acct.get("AccountLabel", "")
                    row["MaskedAccount"] = row.get("MaskedAccount") or acct.get("MaskedAccount", "")
        ensure_account_id(row)
    for row in all_balances:
        ensure_account_id(row)
    for row in all_cash:
        ensure_account_id(row)
    for acct in all_accounts.values():
        ensure_account_id(acct)

    write_canonical_csv(
        canon / "orders.csv",
        ORDERS_FIELDS,
        merged_orders,
        max_file_bytes=max_file_bytes,
    )
    write_canonical_csv(
        canon / "account_history.csv",
        ACCOUNT_HISTORY_FIELDS,
        merged_history,
        max_file_bytes=max_file_bytes,
    )
    write_canonical_csv(
        canon / "accounts.csv",
        ACCOUNTS_FIELDS,
        list(all_accounts.values()),
        max_file_bytes=max_file_bytes,
    )
    write_canonical_csv(
        canon / "balances.csv",
        BALANCES_FIELDS,
        all_balances,
        max_file_bytes=max_file_bytes,
    )
    write_canonical_csv(
        canon / "cash.csv",
        CASH_FIELDS,
        all_cash,
        max_file_bytes=max_file_bytes,
    )
    write_canonical_csv(
        canon / "positions_lot_level.csv",
        POSITION_LOT_LEVEL_FIELDS,
        all_positions,
        max_file_bytes=max_file_bytes,
    )
    write_canonical_csv(
        canon / "ingestion_manifest.csv",
        INGESTION_MANIFEST_FIELDS,
        manifest_rows,
        max_file_bytes=max_file_bytes,
    )

    derived_stats = rebuild_derived_cash_tables(
        canon, merged_history, all_cash, max_file_bytes=max_file_bytes
    )

    return {
        "rebuiltAtLocal": rebuilt_at,
        "orderRows": len(merged_orders),
        "historyRows": len(merged_history),
        "accountRows": len(all_accounts),
        "balanceRows": len(all_balances),
        "positionRows": len(all_positions),
        "manifestRows": len(manifest_rows),
        "zeroRowRawPaths": zero_row_raw_paths,
        "reportedTotals": reported_totals,
        "validationIssues": validation_issues,
        **derived_stats,
    }
