"""Template filters for Fava.

All functions in this module will be automatically added as template filters.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from re import sub
from typing import TYPE_CHECKING
from unicodedata import normalize

from fava.context import g

if TYPE_CHECKING:  # pragma: no cover
    from collections.abc import Sequence
    from typing import TypeVar

    from fava.beans.abc import Directive
    from fava.beans.abc import Meta
    from fava.beans.abc import MetaValue
    from fava.beans.abc import Posting

    T = TypeVar("T")


ZERO = Decimal()


def meta_items(
    meta: Meta | None, hidden_keys: Sequence[str] = ()
) -> list[tuple[str, MetaValue]]:
    """Remove internal keys, and the given hidden keys, from a dictionary."""
    if not meta:  # pragma: no cover
        return []
    return [
        (key, value)
        for key, value in meta.items()
        if not (
            key in {"filename", "lineno"}
            or key.startswith("__")
            or key in hidden_keys
        )
    ]


def single_income_or_expense_posting(entry: Directive) -> Posting | None:
    """The transaction's only Income or Expenses posting, to show as its "destination" in the journal.

    None unless the entry has exactly one Income posting and no Expenses posting, or vice versa.
    """
    postings = getattr(entry, "postings", None) or []
    income = [p for p in postings if p.account.startswith("Income:")]
    expenses = [p for p in postings if p.account.startswith("Expenses:")]
    if len(income) + len(expenses) == 1:
        return (income or expenses)[0]
    return None


def replace_numbers(value: T) -> str | None:
    """Replace numbers, to be used in incognito mode."""
    return sub(r"[0-9]", "X", str(value)) if value is not None else None


def passthrough_numbers(value: T) -> T:
    """Pass through value unchanged."""
    return value


def format_currency(value: Decimal, currency: str | None = None) -> str:
    """Format a value using the derived precision for a specified currency."""
    return g.ledger.format_decimal(value or ZERO, currency)


FLAGS_TO_TYPES = {"*": "cleared", "!": "pending"}


def flag_to_type(flag: str) -> str:
    """Names for entry flags."""
    return FLAGS_TO_TYPES.get(flag, "other")


def basename(file_path: str) -> str:
    """Return the basename of a filepath."""
    return normalize("NFC", Path(file_path).name)
