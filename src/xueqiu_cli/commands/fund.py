"""Fund CLI."""

from __future__ import annotations

import click

from xueqiu_cli.core.render import render
from xueqiu_cli.api import fund as fund_api
from xueqiu_cli.commands._util import as_render_rows
from xueqiu_cli.client import XueqiuClient


@click.group()
def fund() -> None:
    """Fund profile and NAV series."""
    pass


@fund.command("detail")
@click.argument("symbol")
@click.pass_context
def detail_cmd(ctx: click.Context, symbol: str) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = fund_api.detail(client, symbol)
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"Fund {symbol}")
    finally:
        client.close()


@fund.command("nav")
@click.argument("symbol")
@click.option("--limit", default=30, type=int, show_default=True)
@click.pass_context
def nav_cmd(ctx: click.Context, symbol: str, limit: int) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = fund_api.nav_history(client, symbol, limit=limit)
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"NAV {symbol}")
    finally:
        client.close()
