"""Trending posts and topics."""

from __future__ import annotations

import click

from xueqiu_cli.core.render import render
from xueqiu_cli.api import post as post_api
from xueqiu_cli.commands._util import as_render_rows
from xueqiu_cli.client import XueqiuClient


@click.group()
def trending() -> None:
    """Hot community signals."""
    pass


@trending.command("posts")
@click.option("--limit", default=10, type=int, show_default=True)
@click.pass_context
def posts_cmd(ctx: click.Context, limit: int) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = post_api.trending_posts(client, limit=limit)
        render(as_render_rows(data), fmt=ctx.obj["format"], title="Trending posts")
    finally:
        client.close()


@trending.command("topics")
@click.pass_context
def topics_cmd(ctx: click.Context) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = post_api.trending_topics(client)
        render(as_render_rows(data), fmt=ctx.obj["format"], title="Trending topics")
    finally:
        client.close()
