import re
from datetime import date

from ..adapters.schwab.csv_format import TRANSACTIONS, TYPES
from .base_importer import TransactionNormalizer
from .normalizer import Account
from .validators import session_date, validation

__all__ = ["TRANSACTIONS", "transaction_importer"]


def _schwab_trade_date(value: str, field: str, row: int) -> date | None:
    parts = re.split(r"\s+as\s+of\s+", value.strip(), flags=re.IGNORECASE)
    if len(parts) == 1:
        return session_date(value, field, row)
    if len(parts) != 2:
        raise validation(f"{field} 不是支持的日期格式。", row)
    posted, effective = (session_date(part, field, row) for part in parts)
    if posted is None or effective is None:
        raise validation(f"{field} 不是支持的日期格式。", row)
    return effective


def transaction_importer(account: Account, source_file: str) -> TransactionNormalizer:
    return TransactionNormalizer(
        account, source_file, TYPES, parse_trade_date=_schwab_trade_date
    )
