"""Xueqiu auth CLI."""

from __future__ import annotations

import sys

import click

from xueqiu_cli.core.render import render
from xueqiu_cli.auth_provider import XueqiuAuthProvider


@click.group()
def auth() -> None:
    """Login, logout, and session status."""
    pass


@auth.command("login")
@click.option("--manual", is_flag=True, help="Paste cookies manually instead of browser login")
@click.pass_context
def login_cmd(ctx: click.Context, manual: bool) -> None:
    XueqiuAuthProvider().login(manual=manual)


@auth.command("logout")
@click.pass_context
def logout_cmd(ctx: click.Context) -> None:
    XueqiuAuthProvider().logout()


@auth.command("status")
@click.pass_context
def status_cmd(ctx: click.Context) -> None:
    XueqiuAuthProvider().status()


@auth.command("whoami")
@click.pass_context
def whoami_cmd(ctx: click.Context) -> None:
    provider = XueqiuAuthProvider()
    info = provider.whoami()
    if info is None:
        sys.exit(10)
    render(
        info,
        fmt=ctx.obj["format"],
        columns=["id", "name", "followers_count", "status_count", "description"],
        title="Current user",
    )
