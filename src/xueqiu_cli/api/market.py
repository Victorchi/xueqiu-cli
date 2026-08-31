"""Market-wide APIs — indices, hot list, screener."""

from __future__ import annotations

from typing import Any

from xueqiu_cli.api.common import ensure_api_ok
from xueqiu_cli.client import XueqiuClient

_DEFAULT_INDICES = (
    "SH000001",
    "SZ399001",
    "SZ399006",
    "SH000300",
    "SH000688",
    "HSI",
)


def indices(client: XueqiuClient) -> dict[str, Any]:
    symbols = ",".join(_DEFAULT_INDICES)
    data = client.get_stock_api(
        "/v5/stock/realtime/quotec.json",
        params={"symbol": symbols},
    )
    return ensure_api_ok(data)  # type: ignore[return-value]


def hot_stocks(client: XueqiuClient) -> dict[str, Any]:
    data = client.get_api("/stock/hot_stock/list.json", params={})
    return ensure_api_ok(data)  # type: ignore[return-value]


def screen(
    client: XueqiuClient,
    *,
    market: str = "a",
    pe_range: str | None = None,
    pb_range: str | None = None,
    page: int = 1,
    size: int = 30,
) -> dict[str, Any]:
    market_map = {"a": "cn", "hk": "hk", "us": "us"}
    m = market_map.get(market.lower(), "cn")
    params: dict[str, Any] = {
        "category": "1",
        "size": size,
        "page": page,
        "order": "desc",
        "orderby": "percent",
        "market": m,
    }
    if pe_range and "," in pe_range:
        lo, hi = pe_range.split(",", 1)
        params["pe_min"] = lo.strip()
        params["pe_max"] = hi.strip()
    if pb_range and "," in pb_range:
        lo, hi = pb_range.split(",", 1)
        params["pb_min"] = lo.strip()
        params["pb_max"] = hi.strip()
    data = client.get_stock_api("/v5/stock/screener/screen/summary.json", params=params)
    return ensure_api_ok(data)  # type: ignore[return-value]
