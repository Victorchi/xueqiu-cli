"""Stock data API — quotes, K-line, fundamentals, news, brief."""

from __future__ import annotations

import time
from typing import Any, Literal

from xueqiu_cli.core.errors import APIError
from xueqiu_cli.api.common import ensure_api_ok
from xueqiu_cli.client import XueqiuClient
from xueqiu_cli.symbols import normalize

ReportType = Literal["income", "balance", "cashflow"]


def quote(client: XueqiuClient, symbol: str) -> dict[str, Any]:
    sym = normalize(symbol)
    data = client.get_stock_api("/v5/stock/realtime/quotec.json", params={"symbol": sym})
    return ensure_api_ok(data)  # type: ignore[return-value]


def multi_quote(client: XueqiuClient, symbols: list[str]) -> dict[str, Any]:
    syms = ",".join(normalize(s) for s in symbols)
    data = client.get_stock_api("/v5/stock/realtime/quotec.json", params={"symbol": syms})
    return ensure_api_ok(data)  # type: ignore[return-value]


def kline(
    client: XueqiuClient,
    symbol: str,
    *,
    period: str = "day",
    limit: int = 30,
) -> dict[str, Any]:
    sym = normalize(symbol)
    period_param = {"day": "day", "week": "week", "month": "month", "year": "year"}.get(
        period, "day"
    )
    begin = int(time.time() * 1000)
    params: dict[str, Any] = {
        "symbol": sym,
        "begin": begin,
        "period": period_param,
        "type": "before",
        "indicator": "kline",
        "count": -abs(limit),
    }
    try:
        data = client.get_stock_api("/v5/stock/chart/kline.json", params=params)
        return ensure_api_ok(data)  # type: ignore[return-value]
    except APIError:
        alt = client.get_stock_api(
            "/stock/forchartk/stockpage.json",
            params={
                "symbol": sym,
                "period": {
                    "day": "1day",
                    "week": "1week",
                    "month": "1month",
                    "year": "1year",
                }[period],
                "type": "normal",
                "indicator": "kline",
            },
        )
        return ensure_api_ok(alt)  # type: ignore[return-value]


def detail(client: XueqiuClient, symbol: str) -> dict[str, Any]:
    sym = normalize(symbol)
    data = client.get_stock_api("/v5/stock/company/info.json", params={"symbol": sym})
    return ensure_api_ok(data)  # type: ignore[return-value]


def finance(
    client: XueqiuClient,
    symbol: str,
    *,
    report: ReportType = "income",
) -> dict[str, Any]:
    sym = normalize(symbol)
    paths = {
        "income": "/v5/stock/finance/cn/income.json",
        "balance": "/v5/stock/finance/cn/balance.json",
        "cashflow": "/v5/stock/finance/cn/cash_flow.json",
    }
    data = client.get_stock_api(
        paths[report],
        params={"symbol": sym, "type": "all", "count": 10},
    )
    return ensure_api_ok(data)  # type: ignore[return-value]


def capital(client: XueqiuClient, symbol: str) -> dict[str, Any]:
    sym = normalize(symbol)
    data = client.get_stock_api(
        "/v5/stock/capital/flow.json",
        params={"symbol": sym, "count": 30},
    )
    return ensure_api_ok(data)  # type: ignore[return-value]


def holders(client: XueqiuClient, symbol: str) -> dict[str, Any]:
    sym = normalize(symbol)
    data = client.get_stock_api(
        "/v5/stock/holder/top10.json",
        params={"symbol": sym},
    )
    return ensure_api_ok(data)  # type: ignore[return-value]


def news(client: XueqiuClient, symbol: str, *, count: int = 10) -> dict[str, Any]:
    """Fetch recent stock-related posts/news from the stock timeline."""
    sym = normalize(symbol)
    data = client.get_api(
        "/statuses/stock_timeline.json",
        params={"symbol": sym, "count": count, "source": "stock"},
    )
    return ensure_api_ok(data)  # type: ignore[return-value]


def brief(client: XueqiuClient, symbol: str) -> dict[str, Any]:
    """Aggregate a stock research brief for writing preparation.

    Collects: quote, 10-day kline, capital flow, latest financials (income), news.
    Each sub-call is best-effort — a single failure won't abort the whole brief.
    """
    sym = normalize(symbol)
    result: dict[str, Any] = {"symbol": sym}

    collectors: list[tuple[str, Any]] = [
        ("quote", lambda: quote(client, symbol)),
        ("kline", lambda: kline(client, symbol, period="day", limit=10)),
        ("capital", lambda: capital(client, symbol)),
        ("finance", lambda: finance(client, symbol, report="income")),
        ("news", lambda: news(client, symbol, count=5)),
    ]
    for key, fn in collectors:
        try:
            result[key] = fn()
        except Exception as e:
            result[key] = {"error": str(e)}

    return result
