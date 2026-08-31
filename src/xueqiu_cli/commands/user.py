"""User profile commands."""

from __future__ import annotations

import click

from xueqiu_cli.core.render import render
from xueqiu_cli.api import user as user_api
from xueqiu_cli.commands._util import as_render_rows
from xueqiu_cli.client import XueqiuClient


@click.group()
def user() -> None:
    """Inspect user profiles and timelines."""
    pass


@user.command("profile")
@click.argument("user_id")
@click.pass_context
def profile_cmd(ctx: click.Context, user_id: str) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = user_api.profile(client, user_id)
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"User {user_id}")
    finally:
        client.close()


@user.command("posts")
@click.argument("user_id")
@click.option("--limit", default=20, type=int, show_default=True)
@click.pass_context
def posts_cmd(ctx: click.Context, user_id: str, limit: int) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = user_api.user_posts(client, user_id, limit=limit)
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"Posts by {user_id}")
    finally:
        client.close()
