"""Xueqiu platform HTTP client — token management, anonymous read support."""

from __future__ import annotations

import json
from typing import Any

import httpx

from xueqiu_cli.core.client import BaseClient
from xueqiu_cli.core.config import load_credentials
from xueqiu_cli.core.errors import APIError


class XueqiuClient(BaseClient):
    platform = "xueqiu"
    base_url = "https://xueqiu.com"
    stock_api = "https://stock.xueqiu.com"
    mp_api = "https://mp.xueqiu.com"

    def _build_cookies(self) -> dict[str, str]:
        creds = load_credentials(self.platform)
        return creds.get("cookies", {})

    def _build_headers(self) -> dict[str, str]:
        headers = super()._build_headers()
        headers["Referer"] = "https://xueqiu.com/"
        headers["Origin"] = "https://xueqiu.com"
        headers["x-requested-with"] = "XMLHttpRequest"
        return headers

    @staticmethod
    def _parse_json(resp: httpx.Response) -> dict[str, Any]:
        """Parse JSON response, raising APIError on decode failure."""
        try:
            return resp.json()
        except (json.JSONDecodeError, ValueError) as e:
            raise APIError(
                f"Invalid JSON response: {e}",
                status_code=resp.status_code,
            )

    def get_api(
        self, path: str, *, params: dict[str, Any] | None = None, base: str | None = None, **kwargs: Any
    ) -> dict[str, Any]:
        """GET a Xueqiu API endpoint. Uses stock_api base for market data."""
        url = f"{base or self.base_url}{path}"
        resp = self.get(url, params=params, **kwargs)
        return self._parse_json(resp)

    def get_stock_api(
        self, path: str, *, params: dict[str, Any] | None = None, **kwargs: Any
    ) -> dict[str, Any]:
        return self.get_api(path, params=params, base=self.stock_api, **kwargs)

    def post_api(
        self, path: str, *, json_data: dict[str, Any] | None = None, **kwargs: Any
    ) -> dict[str, Any]:
        self.require_auth()
        resp = self.post(path, json_data=json_data, **kwargs)
        return self._parse_json(resp)

    def post_form_api(
        self, path: str, *, data: dict[str, Any] | None = None, **kwargs: Any
    ) -> dict[str, Any]:
        """POST application/x-www-form-urlencoded body; JSON response."""
        self.require_auth()
        resp = self.post(path, json_data=None, data=data, **kwargs)
        return self._parse_json(resp)

    def post_stock_form_api(
        self, path: str, *, data: dict[str, Any] | None = None, **kwargs: Any
    ) -> dict[str, Any]:
        """POST form to stock.xueqiu.com."""
        self.require_auth()
        url = f"{self.stock_api}{path}"
        resp = self.post(url, json_data=None, data=data, **kwargs)
        return self._parse_json(resp)

    def mp_get_api(
        self, path: str, *, params: dict[str, Any] | None = None, **kwargs: Any
    ) -> dict[str, Any]:
        """GET mp.xueqiu.com/xq/ API (creator center)."""
        url = f"{self.mp_api}/xq{path}"
        resp = self.get(url, params=params, **kwargs)
        return self._parse_json(resp)

    def mp_post_form_api(
        self, path: str, *, data: dict[str, Any] | None = None, **kwargs: Any
    ) -> dict[str, Any]:
        """POST form to mp.xueqiu.com/xq/ API (creator center)."""
        self.require_auth()
        url = f"{self.mp_api}/xq{path}"
        resp = self.post(url, json_data=None, data=data, **kwargs)
        return self._parse_json(resp)
