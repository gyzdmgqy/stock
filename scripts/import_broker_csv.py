import sys
from pathlib import Path

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    sys.path[:0] = [
        str(root),
        str(root / "broker-gateway/src"),
        str(root / "investment-journal/src"),
    ]

    from broker_gateway.csv_import.__main__ import main

    raise SystemExit(main())
