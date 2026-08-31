"""Helpers for Xueqiu CLI commands."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import click

from xueqiu_cli.core.render import echo_warn


def resolve_content(value: str) -> str:
    """If value starts with @, read text from the following path."""
    if value.startswith("@"):
        path = Path(value[1:]).expanduser()
        return path.read_text(encoding="utf-8")
    return value


def confirm_write(ctx: click.Context, message: str) -> None:
    if ctx.obj.get("yes"):
        return
    if not click.confirm(message):
        raise click.Abort()


def guard_dry_run(ctx: click.Context, action: str) -> bool:
    if ctx.obj.get("dry_run"):
        echo_warn(f"Dry run: skipping {action}")
        return True
    return False


def as_render_rows(payload: Any) -> list[dict[str, Any]] | dict[str, Any]:
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("data", "items", "list", "stocks", "comments", "statuses"):
            v = payload.get(key)
            if isinstance(v, list) and v and isinstance(v[0], dict):
                return v
    return payload
