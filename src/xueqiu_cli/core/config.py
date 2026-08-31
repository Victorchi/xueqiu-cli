"""Per-platform configuration and credential path management."""

from __future__ import annotations

import json
import os
import stat
from pathlib import Path
from typing import Any


def get_base_dir() -> Path:
    """Return the root config directory, respecting XUEQIU_CLI_HOME."""
    env = os.environ.get("XUEQIU_CLI_HOME")
    if env:
        return Path(env).expanduser()
    return Path.home() / ".xueqiu-cli"


def get_platform_dir(platform: str) -> Path:
    """Return the config directory (single-platform CLI, equals base dir)."""
    del platform  # xueqiu-cli is single-platform
    d = get_base_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d


def get_credentials_path(platform: str) -> Path:
    return get_platform_dir(platform) / "credentials.json"


def get_config_path(platform: str) -> Path:
    return get_platform_dir(platform) / "config.toml"


# ── Credential I/O ──────────────────────────────────────


def load_credentials(platform: str) -> dict[str, Any]:
    path = get_credentials_path(platform)
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, ValueError):
        import click
        raise click.ClickException(
            f"Corrupt credentials file: {path}\n"
            f"Hint: Delete it and re-login with `{platform} auth login`"
        )


def save_credentials(platform: str, data: dict[str, Any]) -> None:
    path = get_credentials_path(platform)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)  # 0600


def clear_credentials(platform: str) -> None:
    path = get_credentials_path(platform)
    if path.exists():
        path.unlink()


# ── Config I/O ──────────────────────────────────────────


def load_config(platform: str) -> dict[str, Any]:
    """Load platform config. Returns empty dict if file doesn't exist or is invalid."""
    path = get_config_path(platform)
    if not path.exists():
        return {}
    try:
        import tomllib
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except ImportError:
        return {}
    except Exception:
        import click
        click.echo(
            click.style(f"Warning: Invalid config file {path} — using defaults", fg="yellow"),
            err=True,
        )
        return {}


# ── Helpers ─────────────────────────────────────────────


def redact(value: str, *, keep: int = 4) -> str:
    """Redact a secret value, showing only the last `keep` characters."""
    if len(value) <= keep:
        return "***"
    return "***" + value[-keep:]
