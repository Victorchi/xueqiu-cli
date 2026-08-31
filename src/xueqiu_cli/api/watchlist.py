"""Watchlist (portfolio) API."""

from __future__ import annotations

from typing import Any

from xueqiu_cli.core.config import load_credentials
from xueqiu_cli.api.common import ensure_api_ok
from xueqiu_cli.client import XueqiuClient
from xueqiu_cli.symbols import normalize


def _uid() -> str | None:
    creds = load_credentials("xueqiu")
    cookies = creds.get("cookies", {})
    u = cookies.get("u")
    return str(u) if u else None


def list_stocks(client: XueqiuClient) -> dict[str, Any]:
    uid = _uid()
    if not uid:
        return {}
    data = client.get_stock_api(
        "/v5/stock/portfolio/stock/list.json",
        params={
            "uid": uid,
            "category": "1",
            "size": 1000,
            "page": 1,
        },
    )
    return ensure_api_ok(data)  # type: ignore[return-value]


def add_stock(client: XueqiuClient, symbol: str) -> dict[str, Any]:
    sym = normalize(symbol)
    uid = _uid()
    if not uid:
        return {}
    data = client.post_stock_form_api(
        "/v5/stock/portfolio/stock/add.json",
        data={
            "symbols": sym,
            "category": "1",
            "uid": uid,
        },
    )
    return ensure_api_ok(data)  # type: ignore[return-value]


def remove_stock(client: XueqiuClient, symbol: str) -> dict[str, Any]:
    sym = normalize(symbol)
    uid = _uid()
    if not uid:
        return {}
    data = client.post_stock_form_api(
        "/v5/stock/portfolio/stock/cancel.json",
        data={
            "symbols": sym,
            "category": "1",
            "uid": uid,
        },
    )
    return ensure_api_ok(data)  # type: ignore[return-value]
