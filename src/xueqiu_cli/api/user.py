"""User profile and timelines."""

from __future__ import annotations

from typing import Any

from xueqiu_cli.api.common import ensure_api_ok
from xueqiu_cli.client import XueqiuClient


def profile(client: XueqiuClient, user_id: str) -> dict[str, Any]:
    data = client.get_api("/user/show.json", params={"id": user_id})
    return ensure_api_ok(data)  # type: ignore[return-value]


def user_posts(client: XueqiuClient, user_id: str, *, limit: int = 20) -> dict[str, Any]:
    data = client.get_api(
        "/v4/statuses/user_timeline.json",
        params={"user_id": user_id, "count": limit},
    )
    return ensure_api_ok(data)  # type: ignore[return-value]
