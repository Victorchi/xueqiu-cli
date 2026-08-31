"""Comment commands."""

from __future__ import annotations

import click

from xueqiu_cli.core.render import echo_success, render
from xueqiu_cli.api import comment as comment_api
from xueqiu_cli.commands._util import as_render_rows, confirm_write, guard_dry_run, resolve_content
from xueqiu_cli.client import XueqiuClient


@click.group()
def comment() -> None:
    """List and manage comments on a post."""


@comment.command("list")
@click.argument("post_id")
@click.option("--limit", default=20, type=int, show_default=True)
@click.option("--sort", type=click.Choice(["hot", "new", "old"]), default="hot", show_default=True)
@click.pass_context
def list_cmd(ctx: click.Context, post_id: str, limit: int, sort: str) -> None:
    """List comments on a post (v3 API)."""
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = comment_api.list_comments(client, post_id, limit=limit, sort=sort)
        render(as_render_rows(data), fmt=ctx.obj["format"], title=f"Comments on {post_id}")
    finally:
        client.close()


@comment.command("create")
@click.option("--post", "post_id", required=True, help="Post ID to comment on")
@click.option("--content", required=True, help="Comment body or @file")
@click.option("--reply-to", "reply_to", default=None, help="Comment ID to reply to")
@click.pass_context
def create_cmd(ctx: click.Context, post_id: str, content: str, reply_to: str | None) -> None:
    """Post a comment or reply. Use --reply-to for replying to a specific comment."""
    text = resolve_content(content)
    action = "Reply to this comment?" if reply_to else "Publish this comment?"
    confirm_write(ctx, action)
    if guard_dry_run(ctx, "comment create"):
        return
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = comment_api.create_comment(client, post_id, text, reply_to_comment_id=reply_to)
        title = "Reply" if reply_to else "Comment"
        render(as_render_rows(data), fmt=ctx.obj["format"], title=title)
        echo_success("Reply submitted." if reply_to else "Comment submitted.")
    finally:
        client.close()


@comment.command("delete")
@click.argument("comment_id")
@click.pass_context
def delete_cmd(ctx: click.Context, comment_id: str) -> None:
    """Delete a comment by ID."""
    confirm_write(ctx, f"Delete comment {comment_id}?")
    if guard_dry_run(ctx, "comment delete"):
        return
    client = XueqiuClient(debug=ctx.obj["debug"])
    try:
        data = comment_api.delete_comment(client, comment_id)
        render(as_render_rows(data), fmt=ctx.obj["format"], title="Deleted")
        echo_success("Delete request sent.")
    finally:
        client.close()
