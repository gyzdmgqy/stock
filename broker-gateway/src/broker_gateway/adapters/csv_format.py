from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from shared.enums import TransactionType

Section = Literal["transactions", "positions", "cash"]


def label(value: str) -> str:
    return " ".join(value.strip().casefold().split())


@dataclass(frozen=True)
class CsvFormat:
    section: Section
    required: frozenset[str]
    aliases: dict[str, tuple[str, ...]]
    rejected_header: tuple[frozenset[str], str] | None = None
    header_key: Callable[[str], str] = label
    parse_observed_at: Callable[[list[str]], datetime | None] | None = None

    def rejection(self, header: list[str]) -> str | None:
        if self.rejected_header is None:
            return None
        columns, message = self.rejected_header
        return message if columns <= {label(cell) for cell in header} else None

    def columns(self, header: list[str]) -> dict[str, list[int]]:
        keys = [self.header_key(cell) for cell in header]
        return {
            field: [idx for idx, key in enumerate(keys) if key in names]
            for field, names in self.aliases.items()
            if any(key in names for key in keys)
        }


ACCOUNT = {"source_account": ("account number", "account #", "account id")}
CURRENCY = {"currency": ("currency",)}
IDENTIFIERS = {
    "broker_transaction_id": ("transaction id", "execution id", "trade id"),
    "broker_order_id": ("order id", "order number"),
    "order_type": ("order type",),
    "transaction_time": ("transaction time", "execution time"),
}
CASH = CsvFormat(
    "cash",
    frozenset({"currency"}),
    {
        **ACCOUNT,
        **CURRENCY,
        "cash_balance": ("cash balance",),
        "available_to_trade": ("available to trade", "cash available to trade"),
    },
)

COMMON_TYPES = {
    "buy": TransactionType.BUY,
    "sell": TransactionType.SELL,
    "dividend": TransactionType.DIVIDEND,
    "interest": TransactionType.INTEREST,
    "transfer": TransactionType.TRANSFER,
    "fee": TransactionType.FEE,
    "cash sweep": TransactionType.CASH_SWEEP,
}
