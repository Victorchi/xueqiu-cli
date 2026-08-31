"""Global publish cooldown — enforces minimum interval between posts.

Prevents batch-posting behaviour that triggers platform AI detection.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import click

from xueqiu_cli.core.config import get_platform_dir

MIN_INTERVAL_SECONDS = 20 * 60  # 20 minutes

_COOLDOWN_FILE = "last_publish.json"


def _cooldown_path(platform: str) -> Path:
    return get_platform_dir(platform) / _COOLDOWN_FILE


def _read(platform: str) -> float:
    path = _cooldown_path(platform)
    if not path.exists():
        return 0.0
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return float(data.get("ts", 0))
    except (json.JSONDecodeError, ValueError, TypeError):
        return 0.0


def record_publish(platform: str) -> None:
    """Record current time as last publish timestamp."""
    path = _cooldown_path(platform)
    path.write_text(
        json.dumps({"ts": time.time()}, indent=2),
        encoding="utf-8",
    )


def check_cooldown(platform: str) -> None:
    """Abort with error if last publish was less than 20 minutes ago.

    Raises click.ClickException if cooldown hasn't elapsed.
    """
    last = _read(platform)
    if last <= 0:
        return
    elapsed = time.time() - last
    remaining = MIN_INTERVAL_SECONDS - elapsed
    if remaining > 0:
        mins = int(remaining // 60)
        secs = int(remaining % 60)
        raise click.ClickException(
            f"冷却中：距上次发帖不足 20 分钟，还需等待 {mins}分{secs}秒。\n"
            f"此限制防止批量发帖触发平台 AI 检测。"
        )
