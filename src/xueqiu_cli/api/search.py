"""Search API."""

from __future__ import annotations

from typing import Any, Literal

from xueqiu_cli.api.common import ensure_api_ok
from xueqiu_cli.client import XueqiuClient

SearchType = Literal["stock", "user", "post"]


def search(
    client: XueqiuClient,
    keyword: str,
    *,
    type_: SearchType = "stock",
    limit: int = 20,
) -> dict[str, Any]:
    type_map = {
        "stock": "stock",
        "user": "user",
        "post": "status",
    }
    params: dict[str, Any] = {
        "q": keyword,
        "count": limit,
        "type": type_map.get(type_, "stock"),
    }
    data = client.get_api("/query/v1/search.json", params=params)
    return ensure_api_ok(data)  # type: ignore[return-value]
