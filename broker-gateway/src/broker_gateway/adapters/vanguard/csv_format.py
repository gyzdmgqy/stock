import re
from datetime import datetime
from zoneinfo import ZoneInfo

from shared.enums import TransactionType

from ..csv_format import ACCOUNT, COMMON_TYPES, CURRENCY, IDENTIFIERS, CsvFormat, label

_OVERVIEW_PRICE = re.compile(
    r"as of (\d{1,2}/\d{1,2}/\d{4}) (\d{1,2}):(\d{2}) ([ap])\.?m\.?, et current price"
)
_EASTERN = ZoneInfo("America/New_York")


def _position_header_key(cell: str) -> str:
    key = label(cell)
    return "current price" if _OVERVIEW_PRICE.fullmatch(key) else key


def _overview_observed_at(header: list[str]) -> datetime | None:
    times: set[datetime] = set()
    for cell in header:
        if match := _OVERVIEW_PRICE.fullmatch(label(cell)):
            day, hour, minute, am_pm = match.groups()
            if not 1 <= int(hour) <= 12:
                raise ValueError("invalid 12-hour timestamp")
            instant = datetime.strptime(day, "%m/%d/%Y").replace(
                hour=int(hour) % 12 + (12 if am_pm == "p" else 0),
                minute=int(minute),
                tzinfo=_EASTERN,
            )
            if instant.utcoffset() != instant.replace(fold=1).utcoffset():
                raise ValueError("ambiguous or nonexistent Eastern timestamp")
            times.add(instant)
    if len(times) > 1:
        raise ValueError("conflicting overview timestamps")
    return next(iter(times), None)


TRANSACTIONS = CsvFormat(
    "transactions",
    frozenset({"trade_date", "action", "symbol"}),
    {
        **ACCOUNT,
        **CURRENCY,
        **IDENTIFIERS,
        "trade_date": ("trade date",),
        "settlement_date": ("settlement date",),
        "action": ("transaction type",),
        "symbol": ("symbol", "ticker"),
        "quantity": ("shares", "quantity"),
        "price": ("share price", "price"),
        "fee": ("commissions and fees", "commission fees", "commission fee", "fees"),
        "net_amount": ("net amount", "amount"),
        "gross_amount": ("principal amount", "gross amount"),
    },
)
POSITIONS = CsvFormat(
    "positions",
    frozenset({"symbol", "quantity", "market_value"}),
    {
        **ACCOUNT,
        **CURRENCY,
        "symbol": ("symbol", "ticker"),
        "quantity": ("shares", "quantity"),
        "market_price": ("share price", "current price"),
        "market_value": ("total value", "market value", "current balance"),
        "cost_basis": ("cost basis", "total cost basis"),
        "unrealized_pnl": ("unrealized gain/loss",),
        "unrealized_pnl_percent": ("unrealized gain/loss %",),
        "security_type": ("investment type",),
    },
    rejected_header=(
        frozenset({"symbol/cusip", "cost basis method", "date acquired"}),
        "这是 Vanguard 成本批次明细，请另行导出账户汇总持仓。",
    ),
    header_key=_position_header_key,
    parse_observed_at=_overview_observed_at,
)
TYPES = {
    **COMMON_TYPES,
    "reinvestment": TransactionType.BUY,
    "dividend reinvestment": TransactionType.BUY,
    "capital gain reinvestment": TransactionType.BUY,
    "dividend received": TransactionType.DIVIDEND,
    "interest income": TransactionType.INTEREST,
    "transfer in": TransactionType.TRANSFER,
    "transfer out": TransactionType.TRANSFER,
    "sweep in": TransactionType.CASH_SWEEP,
    "sweep out": TransactionType.CASH_SWEEP,
}
CASH_ROWS = {"cash balance"}
TOTAL_ROWS = {"total", "account total"}
