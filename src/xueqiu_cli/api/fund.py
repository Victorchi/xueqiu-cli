"""Fund detail and NAV history."""

from __future__ import annotations

import re
from typing import Any

from xueqiu_cli.api.common import ensure_api_ok
from xueqiu_cli.client import XueqiuClient


def _fund_symbol(symbol: str) -> str:
    s = symbol.strip().upper()
    if re.fullmatch(r"F\d+", s):
        return s
    if s.isdigit() and len(s) <= 8:
        return f"F{s}"
    return s


def detail(client: XueqiuClient, symbol: str) -> dict[str, Any]:
    sym = _fund_symbol(symbol)
    data = client.get_stock_api("/v5/fund/detail/info.json", params={"symbol": sym})
    return ensure_api_ok(data)  # type: ignore[return-value]


def nav_history(client: XueqiuClient, symbol: str, *, limit: int = 30) -> dict[str, Any]:
    sym = _fund_symbol(symbol)
    data = client.get_stock_api(
        "/v5/fund/history/nav.json",
        params={"symbol": sym, "count": limit},
    )
    return ensure_api_ok(data)  # type: ignore[return-value]
