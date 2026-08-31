"""Watchlist commands."""

from __future__ import annotations

import click

from xueqiu_cli.core.render import echo_error, echo_success, render
from xueqiu_cli.api import watchlist as watch_api
from xueqiu_cli.commands._util import as_render_rows, confirm_write, guard_dry_run
from xueqiu_cli.client import XueqiuClient


@click.group()
def watchlist() -> None:
    """Manage default portfolio / watchlist."""
    pass


@watchlist.command("list")
@click.pass_context
def list_cmd(ctx: click.Context) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = watch_api.list_stocks(client)
        if not data:
            echo_error("Not logged in or missing user id cookie `u`.")
            return
        render(as_render_rows(data), fmt=ctx.obj["format"], title="Watchlist")
    finally:
        client.close()


@watchlist.command("add")
@click.argument("symbol")
@click.pass_context
def add_cmd(ctx: click.Context, symbol: str) -> None:
    confirm_write(ctx, f"Add {symbol} to watchlist?")
    if guard_dry_run(ctx, "watchlist add"):
        return
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = watch_api.add_stock(client, symbol)
        if not data:
            echo_error("Not logged in or missing user id cookie `u`.")
            return
        render(as_render_rows(data), fmt=ctx.obj["format"], title="Add result")
        echo_success("Request completed.")
    finally:
        client.close()


@watchlist.command("remove")
@click.argument("symbol")
@click.pass_context
def remove_cmd(ctx: click.Context, symbol: str) -> None:
    confirm_write(ctx, f"Remove {symbol} from watchlist?")
    if guard_dry_run(ctx, "watchlist remove"):
        return
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = watch_api.remove_stock(client, symbol)
        if not data:
            echo_error("Not logged in or missing user id cookie `u`.")
            return
        render(as_render_rows(data), fmt=ctx.obj["format"], title="Remove result")
        echo_success("Request completed.")
    finally:
        client.close()
