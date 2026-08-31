"""Xueqiu CLI entry point."""

from __future__ import annotations

import click

from xueqiu_cli.core.render import set_no_color


@click.group()
@click.option("--debug", is_flag=True, default=False, help="Print HTTP debug traces (secrets redacted)")
@click.option("--format", "fmt", type=click.Choice(["json", "table", "csv", "markdown"]), default=None, help="Output format")
@click.option("--no-color", is_flag=True, default=False, help="Disable colored output")
@click.option("--yes", "-y", is_flag=True, default=False, help="Skip confirmations")
@click.option("--dry-run", is_flag=True, default=False, help="Parse only, don't submit")
@click.version_option(package_name="xueqiu-cli", prog_name="xueqiu")
@click.pass_context
def cli(ctx: click.Context, debug: bool, fmt: str | None, no_color: bool, yes: bool, dry_run: bool) -> None:
    """雪球 CLI — 行情、K线、基金、帖子、自选股"""
    ctx.ensure_object(dict)
    ctx.obj["debug"] = debug
    ctx.obj["format"] = fmt
    ctx.obj["no_color"] = no_color
    ctx.obj["yes"] = yes
    ctx.obj["dry_run"] = dry_run
    ctx.obj["platform"] = "xueqiu"
    if no_color:
        set_no_color(True)


# ── Register command groups ──────────────────────────────

from xueqiu_cli.commands.auth import auth  # noqa: E402
from xueqiu_cli.commands.stock import stock  # noqa: E402
from xueqiu_cli.commands.market import market  # noqa: E402
from xueqiu_cli.commands.watchlist import watchlist  # noqa: E402
from xueqiu_cli.commands.post import post  # noqa: E402
from xueqiu_cli.commands.comment import comment  # noqa: E402
from xueqiu_cli.commands.user import user  # noqa: E402
from xueqiu_cli.commands.trending import trending  # noqa: E402
from xueqiu_cli.commands.search import search  # noqa: E402
from xueqiu_cli.commands.fund import fund  # noqa: E402

from xueqiu_cli.core.render import render  # noqa: E402
from xueqiu_cli.api import stock as stock_api  # noqa: E402
from xueqiu_cli.client import XueqiuClient  # noqa: E402
from xueqiu_cli.commands._util import as_render_rows  # noqa: E402

cli.add_command(auth)
cli.add_command(stock)
cli.add_command(market)
cli.add_command(watchlist)
cli.add_command(post)
cli.add_command(comment)
cli.add_command(user)
cli.add_command(trending)
cli.add_command(search)
cli.add_command(fund)


@cli.command("quote")
@click.argument("symbol")
@click.pass_context
def quote_shortcut(ctx: click.Context, symbol: str) -> None:
    """实时行情（快捷命令）"""
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = stock_api.quote(client, symbol)
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"Quote {symbol}")
    finally:
        client.close()
