"""Stock quote, K-line, fundamentals CLI."""

from __future__ import annotations

import click

from xueqiu_cli.core.render import render
from xueqiu_cli.api import stock as stock_api
from xueqiu_cli.commands._util import as_render_rows
from xueqiu_cli.client import XueqiuClient


@click.group()
def stock() -> None:
    """Quotes, charts, fundamentals, capital flow, holders."""
    pass


@stock.command("quote")
@click.argument("symbol")
@click.pass_context
def quote_cmd(ctx: click.Context, symbol: str) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = stock_api.quote(client, symbol)
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"Quote {symbol}")
    finally:
        client.close()


@stock.command("kline")
@click.argument("symbol")
@click.option(
    "--period",
    type=click.Choice(["day", "week", "month", "year"]),
    default="day",
    show_default=True,
)
@click.option("--limit", default=30, show_default=True, type=int)
@click.pass_context
def kline_cmd(ctx: click.Context, symbol: str, period: str, limit: int) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = stock_api.kline(client, symbol, period=period, limit=limit)
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"Kline {symbol}")
    finally:
        client.close()


@stock.command("detail")
@click.argument("symbol")
@click.pass_context
def detail_cmd(ctx: click.Context, symbol: str) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = stock_api.detail(client, symbol)
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"Detail {symbol}")
    finally:
        client.close()


@stock.command("finance")
@click.argument("symbol")
@click.option(
    "--report",
    type=click.Choice(["income", "balance", "cashflow"]),
    default="income",
    show_default=True,
)
@click.pass_context
def finance_cmd(ctx: click.Context, symbol: str, report: str) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = stock_api.finance(client, symbol, report=report)  # type: ignore[arg-type]
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"Finance {symbol}")
    finally:
        client.close()


@stock.command("capital")
@click.argument("symbol")
@click.pass_context
def capital_cmd(ctx: click.Context, symbol: str) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = stock_api.capital(client, symbol)
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"Capital {symbol}")
    finally:
        client.close()


@stock.command("holders")
@click.argument("symbol")
@click.pass_context
def holders_cmd(ctx: click.Context, symbol: str) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = stock_api.holders(client, symbol)
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"Holders {symbol}")
    finally:
        client.close()


@stock.command("news")
@click.argument("symbol")
@click.option("--count", default=10, show_default=True, type=int, help="Number of news items")
@click.pass_context
def news_cmd(ctx: click.Context, symbol: str, count: int) -> None:
    """Recent stock-related posts and news."""
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = stock_api.news(client, symbol, count=count)
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"News {symbol}")
    finally:
        client.close()


@stock.command("brief")
@click.argument("symbol")
@click.pass_context
def brief_cmd(ctx: click.Context, symbol: str) -> None:
    """Aggregated research brief: quote + 10-day kline + capital flow + news.

    Use before writing to get a quick overview of the stock's recent activity.
    """
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = stock_api.brief(client, symbol)
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"Brief {symbol}")
    finally:
        client.close()
