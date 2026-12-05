from datetime import datetime

from shared.models import PortfolioSnapshot

from ..adapters.vanguard.csv_format import CASH_ROWS, POSITIONS, TOTAL_ROWS
from .base_importer import normalize_position as normalize_common_position
from .normalizer import Account

__all__ = ["CASH_ROWS", "POSITIONS", "TOTAL_ROWS", "normalize_position"]


def normalize_position(
    fields: dict[str, str], row: int, account: Account, observed_at: datetime
) -> PortfolioSnapshot:
    fields = fields.copy()
    for field in ("market_price", "market_value"):
        if fields.get(field) == "\u2014":
            fields[field] = ""
    return normalize_common_position(fields, row, account, observed_at)
