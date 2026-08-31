"""Unified search."""

from __future__ import annotations

import click

from xueqiu_cli.core.render import render
from xueqiu_cli.api import search as search_api
from xueqiu_cli.commands._util import as_render_rows
from xueqiu_cli.client import XueqiuClient


@click.command("search")
@click.argument("keyword")
@click.option(
    "--type",
    "type_",
    type=click.Choice(["stock", "user", "post"]),
    default="stock",
    show_default=True,
)
@click.option("--limit", default=20, type=int, show_default=True)
@click.pass_context
def search(
    ctx: click.Context,
    keyword: str,
    type_: str,
    limit: int,
) -> None:
    """Search stocks, users, or posts."""
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = search_api.search(client, keyword, type_=type_, limit=limit)  # type: ignore[arg-type]
        render(as_render_rows(data), fmt=ctx.obj["format"], title="Search")
    finally:
        client.close()
