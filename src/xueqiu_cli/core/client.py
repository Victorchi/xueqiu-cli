"""Shared HTTP client base — cookie injection, UA, retries, rate limiting, debug output."""

from __future__ import annotations

import sys
from typing import Any

import click
import httpx
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from xueqiu_cli.core.config import load_credentials, redact
from xueqiu_cli.core.errors import (
    APIError,
    AuthError,
    NetworkError,
    RateLimitError,
)
from xueqiu_cli.core.rate_limiter import RateLimiter, get_limiter

DEFAULT_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
)


class BaseClient:
    """HTTP client with cookie injection, rate limiting, retries, and debug output."""

    platform: str = ""
    base_url: str = ""

    def __init__(self, *, debug: bool = False) -> None:
        self.debug = debug
        self.limiter: RateLimiter = get_limiter(self.platform)
        self._credentials: dict[str, Any] = {}
        self._client: httpx.Client | None = None

    @property
    def client(self) -> httpx.Client:
        if self._client is None:
            self._client = self._build_client()
        return self._client

    def _build_client(self) -> httpx.Client:
        self._credentials = load_credentials(self.platform)
        cookies = self._build_cookies()
        headers = self._build_headers()

        return httpx.Client(
            base_url=self.base_url,
            headers=headers,
            cookies=cookies,
            timeout=httpx.Timeout(30.0, connect=10.0),
            follow_redirects=True,
        )

    def _build_cookies(self) -> dict[str, str]:
        """Override in platform clients to extract cookies from credentials."""
        return self._credentials.get("cookies", {})

    def _build_headers(self) -> dict[str, str]:
        """Base headers. Platform clients extend with CSRF/signature headers."""
        return {
            "User-Agent": DEFAULT_UA,
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }

    def _inject_platform_headers(self, headers: dict[str, str], method: str, url: str) -> dict[str, str]:
        """Hook for platform-specific header injection (CSRF, signatures). Override in subclasses."""
        return headers

    def is_authenticated(self) -> bool:
        return bool(self._credentials.get("cookies"))

    def require_auth(self) -> None:
        _ = self.client  # ensure credentials are loaded
        if not self.is_authenticated():
            raise AuthError()

    def _debug_request(self, method: str, url: str, headers: dict[str, str]) -> None:
        if not self.debug:
            return
        click.echo(f">>> {method} {url}", err=True)
        for k, v in headers.items():
            display = redact(v) if k.lower() in ("cookie", "authorization", "x-xsrftoken") else v
            click.echo(f"    {k}: {display}", err=True)

    def _debug_response(self, resp: httpx.Response) -> None:
        if not self.debug:
            return
        click.echo(f"<<< {resp.status_code} {resp.reason_phrase}", err=True)
        ct = resp.headers.get("content-type", "")
        click.echo(f"    Content-Type: {ct}", err=True)
        click.echo(f"    Content-Length: {len(resp.content)} bytes", err=True)

    def _classify_error(self, resp: httpx.Response) -> None:
        if resp.status_code == 401 or resp.status_code == 403:
            raise AuthError("Session expired or insufficient permissions")
        if resp.status_code == 429:
            retry_after = self._parse_retry_after(resp.headers.get("retry-after"))
            raise RateLimitError(
                "Rate limited by platform",
                retry_after=retry_after,
            )
        if resp.status_code >= 400:
            raise APIError(
                f"API returned {resp.status_code}",
                status_code=resp.status_code,
                response_body=resp.text[:500],
            )

    @staticmethod
    def _parse_retry_after(value: str | None) -> float | None:
        """Parse Retry-After header (numeric seconds or HTTP-date)."""
        if not value:
            return None
        try:
            return float(value)
        except ValueError:
            pass
        from email.utils import parsedate_to_datetime
        try:
            dt = parsedate_to_datetime(value)
            import datetime
            delta = (dt - datetime.datetime.now(datetime.timezone.utc)).total_seconds()
            return max(0.0, delta)
        except (ValueError, TypeError):
            return None

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_data: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        bucket: str = "read",
        extra_headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        """Execute an HTTP request with rate limiting, retries, and error classification."""
        self.limiter.acquire(bucket)

        url = path if path.startswith("http") else f"{self.base_url}{path}"
        headers = dict(self.client.headers)
        if extra_headers:
            headers.update(extra_headers)
        headers = self._inject_platform_headers(headers, method, url)

        self._debug_request(method, url, headers)

        try:
            resp = self._do_request(method, path, params=params, json_data=json_data, data=data, headers=headers)
        except httpx.TimeoutException as e:
            raise NetworkError(f"Request timed out: {e}")
        except httpx.ConnectError as e:
            raise NetworkError(f"Connection failed: {e}")

        self._debug_response(resp)
        self._classify_error(resp)
        return resp

    @retry(
        retry=retry_if_exception_type((httpx.TimeoutException, httpx.ConnectError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    def _do_request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_data: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        return self.client.request(
            method,
            path,
            params=params,
            json=json_data,
            data=data,
            headers=headers,
        )

    def get(self, path: str, *, params: dict[str, Any] | None = None, **kwargs: Any) -> httpx.Response:
        return self.request("GET", path, params=params, **kwargs)

    def post(self, path: str, *, json_data: dict[str, Any] | None = None, **kwargs: Any) -> httpx.Response:
        return self.request("POST", path, json_data=json_data, bucket="write", **kwargs)

    def put(self, path: str, *, json_data: dict[str, Any] | None = None, **kwargs: Any) -> httpx.Response:
        return self.request("PUT", path, json_data=json_data, bucket="write", **kwargs)

    def delete(self, path: str, **kwargs: Any) -> httpx.Response:
        return self.request("DELETE", path, bucket="write", **kwargs)

    def close(self) -> None:
        if self._client:
            self._client.close()
            self._client = None
