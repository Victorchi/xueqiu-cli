"""Comment APIs — list, reply, delete.

Endpoints reverse-engineered 2026-05-11:
  - List:   GET  /statuses/v3/comments.json
  - Reply:  POST /statuses/reply.json  (requires session_token)
  - Delete: POST /comments/destroy/{id}.json
"""

from __future__ import annotations

from typing import Any

from xueqiu_cli.core.errors import APIError
from xueqiu_cli.api.common import ensure_api_ok
from xueqiu_cli.client import XueqiuClient

_SORT_TYPE = {"hot": 4, "new": 2, "old": 1}


def _get_reply_token(client: XueqiuClient) -> str:
    data = client.get_api(
        "/provider/session/token.json",
        params={"api_path": "/statuses/reply.json"},
    )
    token = data.get("session_token", "")
    if not token:
        raise APIError("Failed to obtain session token for reply")
    return token


def list_comments(
    client: XueqiuClient,
    post_id: str,
    *,
    limit: int = 20,
    sort: str = "hot",
) -> dict[str, Any]:
    data = client.get_api(
        "/statuses/v3/comments.json",
        params={
            "id": post_id,
            "type": _SORT_TYPE.get(sort, 4),
            "size": limit,
            "max_id": -1,
        },
    )
    return ensure_api_ok(data)  # type: ignore[return-value]


def create_comment(
    client: XueqiuClient,
    post_id: str,
    content: str,
    *,
    reply_to_comment_id: str | None = None,
) -> dict[str, Any]:
    """Post a top-level comment or reply to an existing comment.

    Uses /statuses/reply.json (the old /comments/create.json returns 404).
    """
    session_token = _get_reply_token(client)
    html = f"<p>{content}</p>"
    form: dict[str, Any] = {
        "comment": html,
        "forward": "1",
        "id": post_id,
        "split": "true",
        "post_source": "",
        "post_position": "pc_status_feedcard",
        "session_token": session_token,
    }
    if reply_to_comment_id:
        form["cid"] = reply_to_comment_id
    data = client.post_form_api("/statuses/reply.json", data=form)
    return ensure_api_ok(data)  # type: ignore[return-value]


def delete_comment(client: XueqiuClient, comment_id: str) -> dict[str, Any]:
    data = client.post_form_api(f"/comments/destroy/{comment_id}.json", data={})
    return ensure_api_ok(data)  # type: ignore[return-value]
