"""Shared helpers for Xueqiu JSON responses."""

from __future__ import annotations

from typing import Any

from xueqiu_cli.core.errors import APIError


def ensure_api_ok(data: Any) -> Any:
    """Raise APIError when Xueqiu returns a soft failure in JSON."""
    if not isinstance(data, dict):
        return data
    if data.get("error_description"):
        raise APIError(str(data["error_description"]))
    err = data.get("error")
    if err and err not in (None, "", 0, "0"):
        raise APIError(str(err))
    if data.get("success") is False and (data.get("message") or data.get("msg")):
        raise APIError(str(data.get("message") or data.get("msg")))
    return data
