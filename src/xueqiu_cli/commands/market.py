"""Market indices, heat map, screener CLI."""

from __future__ import annotations

import click

from xueqiu_cli.core.render import render
from xueqiu_cli.api import market as market_api
from xueqiu_cli.commands._util import as_render_rows
from xueqiu_cli.client import XueqiuClient


@click.group()
def market() -> None:
    """Indices, hot symbols, stock screener."""
    pass


@market.command("indices")
@click.pass_context
def indices_cmd(ctx: click.Context) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = market_api.indices(client)
        render(as_render_rows(data), fmt=ctx.obj["format"], title="Indices")
    finally:
        client.close()


@market.command("hot")
@click.pass_context
def hot_cmd(ctx: click.Context) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = market_api.hot_stocks(client)
        render(as_render_rows(data), fmt=ctx.obj["format"], title="Hot stocks")
    finally:
        client.close()


@market.command("screen")
@click.option("--market", type=click.Choice(["a", "hk", "us"]), default="a", show_default=True)
@click.option("--pe-range", default=None, help="e.g. 0,20")
@click.option("--pb-range", default=None, help="e.g. 0,3")
@click.option("--page", default=1, type=int)
@click.option("--size", default=30, type=int)
@click.pass_context
def screen_cmd(
    ctx: click.Context,
    market: str,
    pe_range: str | None,
    pb_range: str | None,
    page: int,
    size: int,
) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = market_api.screen(
            client,
            market=market,
            pe_range=pe_range,
            pb_range=pb_range,
            page=page,
            size=size,
        )
        render(as_render_rows(data), fmt=ctx.obj["format"], title="Screener")
    finally:
        client.close()
