"""Offline arithmetic checks for caller-provided synthetic accounting data."""
from decimal import Decimal, localcontext
import re

_MONEY = re.compile(r"(?:0|[1-9][0-9]{0,14})(?:\.[0-9]{1,6})?")
_LIMIT = 10_000


def _rows(payload, key):
    if not isinstance(payload, dict):
        raise ValueError("Expected a JSON object")
    rows = payload.get(key)
    if not isinstance(rows, list) or len(rows) > _LIMIT:
        raise ValueError(f"{key} must be an array with at most {_LIMIT} rows")
    return rows


def _label(value):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 120:
        raise ValueError("Expected a nonempty account or reference string")
    label = value.strip()
    if not label.isprintable():
        raise ValueError("Control characters are not allowed in labels")
    return label


def _amount(value):
    if not isinstance(value, str) or len(value) > 22 or not _MONEY.fullmatch(value):
        raise ValueError("Expected a nonnegative decimal string with at most six fractional digits")
    return Decimal(value)


def _exact(number):
    return format(number, "f")


def trial_balance(payload):
    """Check debit/credit arithmetic; a balanced ledger is not an audit opinion."""
    rows = _rows(payload, "rows")
    counts = {}
    with localcontext() as ctx:
        ctx.prec = 32
        debit = credit = Decimal(0)
        both_sides = []
        for index, row in enumerate(rows, 1):
            if not isinstance(row, dict):
                raise ValueError("Each row must be an object")
            account = _label(row.get("account"))
            d, c = _amount(row.get("debit")), _amount(row.get("credit"))
            debit += d
            credit += c
            counts[account] = counts.get(account, 0) + 1
            if d and c:
                both_sides.append(index)
        difference = debit - credit
        return {
            "row_count": len(rows), "total_debit": _exact(debit),
            "total_credit": _exact(credit), "difference": _exact(difference),
            "balanced": difference == 0,
            "duplicate_accounts": sorted(key for key, n in counts.items() if n > 1),
            "rows_with_both_sides": both_sides,
            "scope": "arithmetic_check_only",
        }


def _group(rows):
    amounts, counts = {}, {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Each row must be an object")
        key, amount = _label(row.get("reference")), _amount(row.get("amount"))
        amounts[key] = amounts.get(key, Decimal(0)) + amount
        counts[key] = counts.get(key, 0) + 1
    return amounts, sorted(key for key, n in counts.items() if n > 1)


def reconcile(payload):
    """Compare sums by exact reference without guessing matches."""
    left, right = _rows(payload, "left"), _rows(payload, "right")
    with localcontext() as ctx:
        ctx.prec = 32
        l_values, l_dupes = _group(left)
        r_values, r_dupes = _group(right)
        shared = l_values.keys() & r_values.keys()
        mismatch = [
            {"reference": key, "left": _exact(l_values[key]),
             "right": _exact(r_values[key]),
             "difference": _exact(l_values[key] - r_values[key])}
            for key in sorted(shared) if l_values[key] != r_values[key]
        ]
        return {
            "matched_reference_count": len(shared) - len(mismatch),
            "left_only": sorted(l_values.keys() - r_values.keys()),
            "right_only": sorted(r_values.keys() - l_values.keys()),
            "amount_mismatches": mismatch,
            "left_duplicate_references": l_dupes, "right_duplicate_references": r_dupes,
            "scope": "exact_reference_aggregate_comparison_only",
        }


HANDLERS = {"audit.trial_balance": trial_balance, "audit.reconcile": reconcile}
