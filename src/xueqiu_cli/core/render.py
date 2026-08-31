"""TTY-aware output rendering — table/text for humans, JSON/CSV for pipes and agents."""

from __future__ import annotations

import csv
import io
import json
import sys
from typing import Any, Sequence

import click
from rich.console import Console
from rich.markdown import Markdown
from rich.table import Table

_console = Console(stderr=True)
_stdout_console = Console()

_no_color: bool = False


def set_no_color(value: bool) -> None:
    """Configure color mode. Call from CLI entry points."""
    global _no_color, _console, _stdout_console
    _no_color = value
    if value:
        _console = Console(stderr=True, no_color=True)
        _stdout_console = Console(no_color=True)


def is_tty() -> bool:
    return sys.stdout.isatty()


def detect_format(explicit: str | None) -> str:
    """Determine output format: explicit flag > TTY detection."""
    if explicit:
        return explicit
    return "table" if is_tty() else "json"


def render(
    data: list[dict[str, Any]] | dict[str, Any],
    *,
    fmt: str | None = None,
    columns: list[str] | None = None,
    title: str | None = None,
) -> None:
    """Render data in the requested format."""
    fmt = detect_format(fmt)

    if isinstance(data, dict):
        data = [data]

    if fmt == "json":
        _render_json(data)
    elif fmt == "csv":
        _render_csv(data, columns=columns)
    elif fmt == "markdown":
        _render_markdown_table(data, columns=columns, title=title)
    else:
        _render_table(data, columns=columns, title=title)


def _render_json(data: list[dict[str, Any]]) -> None:
    output = json.dumps(data, ensure_ascii=False, indent=2) if len(data) != 1 else json.dumps(data[0], ensure_ascii=False, indent=2)
    click.echo(output)


def _render_csv(data: list[dict[str, Any]], *, columns: list[str] | None = None) -> None:
    if not data:
        return
    cols = columns or list(data[0].keys())
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore")
    writer.writeheader()
    for row in data:
        writer.writerow(row)
    click.echo(buf.getvalue(), nl=False)


def _render_table(
    data: list[dict[str, Any]],
    *,
    columns: list[str] | None = None,
    title: str | None = None,
) -> None:
    if not data:
        _stdout_console.print("[dim]No results.[/dim]")
        return

    cols = columns or list(data[0].keys())
    table = Table(title=title, show_lines=False)
    for col in cols:
        table.add_column(col, overflow="fold")

    for row in data:
        table.add_row(*[str(row.get(c, "")) for c in cols])

    _stdout_console.print(table)


def _render_markdown_table(
    data: list[dict[str, Any]],
    *,
    columns: list[str] | None = None,
    title: str | None = None,
) -> None:
    if not data:
        click.echo("No results.")
        return
    cols = columns or list(data[0].keys())
    lines: list[str] = []
    if title:
        lines.append(f"# {title}\n")
    lines.append("| " + " | ".join(cols) + " |")
    lines.append("| " + " | ".join("---" for _ in cols) + " |")
    for row in data:
        lines.append("| " + " | ".join(str(row.get(c, "")) for c in cols) + " |")
    click.echo("\n".join(lines))


def render_text(text: str, *, use_markdown: bool = True) -> None:
    """Render a block of text, with optional Markdown formatting for TTY."""
    if is_tty() and use_markdown:
        _stdout_console.print(Markdown(text))
    else:
        click.echo(text)


def echo_success(msg: str) -> None:
    click.echo(click.style(f"✓ {msg}", fg="green"), err=True)


def echo_info(msg: str) -> None:
    click.echo(click.style(msg, fg="cyan"), err=True)


def echo_warn(msg: str) -> None:
    click.echo(click.style(f"⚠ {msg}", fg="yellow"), err=True)


def echo_error(msg: str) -> None:
    click.echo(click.style(f"✗ {msg}", fg="red"), err=True)
