"""Status / post APIs and trending helpers."""

from __future__ import annotations

from typing import Any

from xueqiu_cli.core.config import load_credentials
from xueqiu_cli.core.errors import APIError, AuthError
from xueqiu_cli.api.common import ensure_api_ok
from xueqiu_cli.client import XueqiuClient
from xueqiu_cli.symbols import normalize as norm_symbol


def _uid() -> str | None:
    c = load_credentials("xueqiu").get("cookies", {})
    u = c.get("u")
    return str(u) if u else None


def list_posts(
    client: XueqiuClient,
    *,
    mine: bool = False,
    user_id: str | None = None,
    limit: int = 20,
) -> dict[str, Any]:
    if user_id:
        data = client.get_api(
            "/v4/statuses/user_timeline.json",
            params={"user_id": user_id, "count": limit},
        )
        return ensure_api_ok(data)  # type: ignore[return-value]
    if mine:
        client.require_auth()
        uid = _uid()
        if not uid:
            raise AuthError("Cannot resolve user ID — cookie 'u' missing. Re-login with `xueqiu auth login`")
        data = client.get_api(
            "/v4/statuses/user_timeline.json",
            params={"user_id": uid, "count": limit},
        )
        return ensure_api_ok(data)  # type: ignore[return-value]
    client.require_auth()
    data = client.get_api("/v4/statuses/home_timeline.json", params={"count": limit})
    return ensure_api_ok(data)  # type: ignore[return-value]


def show_post(client: XueqiuClient, post_id: str) -> dict[str, Any]:
    data = client.get_api("/statuses/show.json", params={"id": post_id})
    return ensure_api_ok(data)  # type: ignore[return-value]


def _get_session_token(client: XueqiuClient, api_path: str = "/statuses/update.json") -> str:
    """Fetch a one-time session token required for write operations."""
    data = client.get_api("/provider/session/token.json", params={"api_path": api_path})
    token = data.get("session_token", "")
    if not token:
        raise APIError("Failed to obtain session token for write operation")
    return token


def _wrap_html(text: str) -> str:
    """Wrap plain text paragraphs in <p> tags for the Xueqiu editor."""
    paragraphs = text.strip().split("\n\n")
    parts: list[str] = []
    for p in paragraphs:
        lines = p.strip().replace("\n", "<br>")
        if lines:
            parts.append(f"<p>{lines}</p>")
    return "".join(parts)


def create_post(
    client: XueqiuClient,
    content: str,
    *,
    stock: str | None = None,
) -> dict[str, Any]:
    session_token = _get_session_token(client)
    html = _wrap_html(content)
    form: dict[str, Any] = {
        "status": html,
        "session_token": session_token,
        "allow_reward": "false",
        "ai_disclose": "0",
    }
    if stock:
        form["cardparam"] = norm_symbol(stock)
    data = client.post_form_api("/statuses/update.json", data=form)
    return ensure_api_ok(data)  # type: ignore[return-value]


def _mp_save_draft(
    client: XueqiuClient,
    title: str,
    html: str,
) -> str:
    """Save article draft via mp.xueqiu.com, returns draft_id."""
    form = {
        "id": "",
        "text": html,
        "title": title,
        "cover_pic": "",
        "flags": "false",
        "original_event": "",
        "legal_user_visible": "false",
        "is_private": "false",
        "allow_reward": "false",
    }
    data = client.mp_post_form_api("/statuses/draft/save.json", data=form)
    draft_id = data.get("id") or data.get("draft_id")
    if not draft_id:
        raise APIError("Failed to save article draft — no draft_id returned")
    return str(draft_id)


def _mp_text_check(client: XueqiuClient, title: str, html: str) -> None:
    """Run content moderation check before publishing."""
    form = {"text": html, "title": title, "type": "0"}
    client.mp_post_form_api("/statuses/text_check.json", data=form)


def _mp_get_session_token(client: XueqiuClient) -> str:
    """Fetch session token from mp.xueqiu.com."""
    data = client.mp_get_api(
        "/provider/session/token.json",
        params={"api_path": "/statuses/update.json"},
    )
    token = data.get("session_token", "")
    if not token:
        raise APIError("Failed to obtain mp session token")
    return token


def create_article(
    client: XueqiuClient,
    title: str,
    content: str,
) -> dict[str, Any]:
    """Publish a long-form article via the creator center (mp.xueqiu.com).

    Flow: save draft → text check → session token → publish.
    """
    html = _wrap_html(content)

    draft_id = _mp_save_draft(client, title, html)
    _mp_text_check(client, title, html)
    session_token = _mp_get_session_token(client)

    form: dict[str, Any] = {
        "title": title,
        "status": html,
        "cover_pic": "",
        "show_cover_pic": "true",
        "original": "false",
        "industry_category_name": "",
        "original_event_id": "",
        "original_event_active": "true",
        "legal_user_visible": "false",
        "is_private": "false",
        "legal_user_state": "open",
        "post_position": "pc_home_post",
        "draft_id": draft_id,
        "allow_reward": "false",
        "session_token": session_token,
    }
    data = client.mp_post_form_api("/statuses/update.json", data=form)
    return ensure_api_ok(data)  # type: ignore[return-value]


def delete_post(client: XueqiuClient, post_id: str) -> dict[str, Any]:
    data = client.post_form_api(f"/statuses/destroy/{post_id}.json", data={})
    return ensure_api_ok(data)  # type: ignore[return-value]


def repost(client: XueqiuClient, post_id: str, *, content: str = "") -> dict[str, Any]:
    form: dict[str, Any] = {"id": post_id}
    if content:
        form["status"] = content
    data = client.post_form_api(f"/statuses/repost/{post_id}.json", data=form)
    return ensure_api_ok(data)  # type: ignore[return-value]


def trending_posts(client: XueqiuClient, *, limit: int = 10) -> dict[str, Any]:
    data = client.get_api(
        "/statuses/hot/listV2.json",
        params={"since_id": -1, "max_id": -1, "size": limit},
    )
    return ensure_api_ok(data)  # type: ignore[return-value]


def trending_topics(client: XueqiuClient) -> dict[str, Any]:
    data = client.get_api("/trending/topics.json", params={})
    return ensure_api_ok(data)  # type: ignore[return-value]
