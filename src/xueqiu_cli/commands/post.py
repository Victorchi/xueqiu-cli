"""Post (status) commands."""

from __future__ import annotations

import click

from xueqiu_cli.core.render import echo_success, render
from xueqiu_cli.api import post as post_api
from xueqiu_cli.commands._util import as_render_rows, confirm_write, guard_dry_run, resolve_content
from xueqiu_cli.client import XueqiuClient


@click.group()
def post() -> None:
    """List, read, compose, delete, and repost updates."""
    pass


@post.command("list")
@click.option("--mine", is_flag=True, help="Current user's timeline (requires login)")
@click.option("--user", "user_id", default=None, help="Public timeline for this user id")
@click.option("--limit", default=20, type=int, show_default=True)
@click.pass_context
def list_cmd(ctx: click.Context, mine: bool, user_id: str | None, limit: int) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = post_api.list_posts(client, mine=mine, user_id=user_id, limit=limit)
        render(as_render_rows(data), fmt=ctx.obj["format"], title="Posts")
    finally:
        client.close()


@post.command("view")
@click.argument("post_id")
@click.pass_context
def view_cmd(ctx: click.Context, post_id: str) -> None:
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = post_api.show_post(client, post_id)
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"Post {post_id}")
    finally:
        client.close()


@post.command("create")
@click.option("--content", required=True, help="Text or @/path/to/file")
@click.option("--stock", default=None, help="Optional related symbol (discussion only)")
@click.option("--article", is_flag=True, help="Publish as long-form article (长文)")
@click.option("--title", default=None, help="Article title (required with --article)")
@click.pass_context
def create_cmd(
    ctx: click.Context,
    content: str,
    stock: str | None,
    article: bool,
    title: str | None,
) -> None:
    text = resolve_content(content)
    if article:
        if not title:
            raise click.UsageError("--title is required when publishing an article (--article)")
        confirm_write(ctx, f"Publish article '{title}' to Xueqiu?")
        if guard_dry_run(ctx, "post create --article"):
            return
        client = XueqiuClient(debug=ctx.obj["debug"])
        try:
            data = post_api.create_article(client, title, text)
            render(as_render_rows(data), fmt=ctx.obj["format"], title="Article Published")
            echo_success("Article published to 长文.")
        finally:
            client.close()
    else:
        confirm_write(ctx, "Submit this post to Xueqiu?")
        if guard_dry_run(ctx, "post create"):
            return
        client = XueqiuClient(debug=ctx.obj["debug"])
        try:
            data = post_api.create_post(client, text, stock=stock)
            render(as_render_rows(data), fmt=ctx.obj["format"], title="Created")
            echo_success("Post submitted.")
        finally:
            client.close()


@post.command("delete")
@click.argument("post_id")
@click.pass_context
def delete_cmd(ctx: click.Context, post_id: str) -> None:
    confirm_write(ctx, f"Delete post {post_id}?")
    if guard_dry_run(ctx, "post delete"):
        return
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = post_api.delete_post(client, post_id)
        render(as_render_rows(data), fmt=ctx.obj["format"], title="Deleted")
        echo_success("Delete request sent.")
    finally:
        client.close()


@post.command("repost")
@click.argument("post_id")
@click.option("--content", default="", help="Optional commentary")
@click.pass_context
def repost_cmd(ctx: click.Context, post_id: str, content: str) -> None:
    confirm_write(ctx, f"Repost {post_id}?")
    if guard_dry_run(ctx, "post repost"):
        return
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = post_api.repost(client, post_id, content=resolve_content(content) if content else "")
        render(as_render_rows(data), fmt=ctx.obj["format"], title="Repost")
        echo_success("Repost submitted.")
    finally:
        client.close()
