"""Xueqiu authentication — browser login, cookie validation, profile."""

from __future__ import annotations

import time
from typing import Any

import click
import httpx

from xueqiu_cli.core.auth import AuthProvider
from xueqiu_cli.core.client import DEFAULT_UA


_XQ_ORIGIN = "https://xueqiu.com"


def _base_headers() -> dict[str, str]:
    return {
        "User-Agent": DEFAULT_UA,
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Referer": f"{_XQ_ORIGIN}/",
        "Origin": _XQ_ORIGIN,
        "x-requested-with": "XMLHttpRequest",
    }


def _unwrap_user_show(data: dict[str, Any]) -> dict[str, Any]:
    root = data.get("user") or data.get("data") or data
    if not isinstance(root, dict):
        root = data
    return {
        "id": root.get("id"),
        "name": root.get("screen_name") or root.get("name") or "",
        "followers_count": root.get("followers_count"),
        "status_count": root.get("status_count"),
        "description": root.get("description") or root.get("verified_description"),
    }



class XueqiuAuthProvider(AuthProvider):
    platform = "xueqiu"

    def qr_login(self) -> dict[str, Any]:
        return self._browser_login()

    def _browser_login(self) -> dict[str, Any]:
        """Open a real browser, let the user log in, then extract cookies."""
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            click.echo(
                click.style(
                    "playwright is not installed. "
                    "Run `pip install playwright && playwright install chromium`, "
                    "or use `xueqiu auth login --manual`.",
                    fg="yellow",
                ),
                err=True,
            )
            return {}

        click.echo("Opening browser — log in to Xueqiu, then close the browser window.", err=True)

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            context = browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
                ),
            )
            page = context.new_page()
            page.goto(f"{_XQ_ORIGIN}/", wait_until="domcontentloaded")

            deadline = time.monotonic() + 300.0
            result: dict[str, Any] = {}

            while time.monotonic() < deadline:
                try:
                    pw_cookies = context.cookies(_XQ_ORIGIN)
                except Exception:
                    break
                cookie_dict = {
                    c["name"]: c["value"]
                    for c in pw_cookies
                    if c.get("value") is not None
                }
                if cookie_dict.get("xq_is_login") == "1" and cookie_dict.get("xq_a_token"):
                    user = self.validate_cookies(cookie_dict)
                    if user is not None:
                        result = {"cookies": cookie_dict, "user": user, "method": "browser"}
                        click.echo(
                            click.style(f"Detected login: {user.get('name', 'unknown')}", fg="green"),
                            err=True,
                        )
                        break
                time.sleep(2.0)

            try:
                browser.close()
            except Exception:
                pass

            return result

    def validate_cookies(self, cookies: dict[str, str]) -> dict[str, Any] | None:
        if not cookies.get("xq_a_token"):
            return None
        headers = _base_headers()
        with httpx.Client(
            base_url=_XQ_ORIGIN,
            headers=headers,
            cookies=cookies,
            follow_redirects=True,
            timeout=httpx.Timeout(30.0, connect=10.0),
        ) as client:
            # /v4/time/current.json may be blocked by WAF; skip to user check
            r = client.get("/v4/time/current.json")
            if r.status_code < 400:
                try:
                    payload = r.json()
                    if isinstance(payload, dict) and payload.get("error_description"):
                        return None
                except Exception:
                    pass
            uid = cookies.get("u")
            if not uid:
                return {"name": "(unknown)", "id": None}
            u = client.get("/user/show.json", params={"id": uid})
            if u.status_code >= 400:
                return {"name": "(unknown)", "id": uid}
            try:
                uj = u.json()
            except Exception:
                return {"name": "(unknown)", "id": uid}
            info = _unwrap_user_show(uj)
            info["id"] = info.get("id") or uid
            if not info.get("name"):
                info["name"] = "(unknown)"
            return info

    def get_user_info(self, credentials: dict[str, Any]) -> dict[str, Any]:
        cookies = credentials.get("cookies", {})
        cached = credentials.get("user")
        info = self.validate_cookies(cookies)
        if info is None:
            raise RuntimeError("Session invalid")
        if isinstance(cached, dict) and cached.get("name") and cached["name"] != "(unknown)":
            merged = {**info, **{k: v for k, v in cached.items() if v}}
            return merged
        return info
