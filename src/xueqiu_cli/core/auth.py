"""Authentication framework — QR code login, manual cookie paste, session management."""

from __future__ import annotations

import json
import sys
import time
from abc import ABC, abstractmethod
from typing import Any

import click

from xueqiu_cli.core.config import (
    clear_credentials,
    load_credentials,
    save_credentials,
    redact,
)
from xueqiu_cli.core.render import echo_error, echo_info, echo_success


class AuthProvider(ABC):
    """Base class for platform authentication providers."""

    platform: str = ""

    @abstractmethod
    def qr_login(self) -> dict[str, Any]:
        """Perform QR code login. Returns credential dict on success."""
        ...

    @abstractmethod
    def validate_cookies(self, cookies: dict[str, str]) -> dict[str, Any] | None:
        """Validate a set of cookies. Returns user info dict or None."""
        ...

    @abstractmethod
    def get_user_info(self, credentials: dict[str, Any]) -> dict[str, Any]:
        """Fetch current user info from credentials."""
        ...

    def login(self, *, manual: bool = False) -> None:
        """Login flow: QR or manual cookie paste."""
        if manual:
            self._manual_login()
        else:
            self._qr_login()

    def _manual_login(self) -> None:
        echo_info(f"Manual cookie login for {self.platform}")
        echo_info("Paste your cookie string (from browser DevTools):")
        raw = click.prompt("Cookie", hide_input=False)

        cookies = self._parse_cookie_string(raw)
        user_info = self.validate_cookies(cookies)
        if user_info is None:
            echo_error("Invalid cookies — could not authenticate")
            sys.exit(10)

        save_credentials(self.platform, {
            "cookies": cookies,
            "user": user_info,
            "method": "manual",
        })
        name = user_info.get("name", "unknown")
        echo_success(f"Logged in as: {name}")

    def _qr_login(self) -> None:
        echo_info(f"QR code login for {self.platform}")
        result = self.qr_login()
        if not result:
            echo_error("QR login failed")
            sys.exit(10)

        save_credentials(self.platform, result)
        name = result.get("user", {}).get("name", "unknown")
        echo_success(f"Logged in as: {name}")

    def logout(self) -> None:
        clear_credentials(self.platform)
        echo_success(f"Logged out from {self.platform}")

    def status(self) -> None:
        creds = load_credentials(self.platform)
        if not creds or not creds.get("cookies"):
            echo_info(f"{self.platform}: Not logged in")
            return

        echo_success(f"{self.platform}: Logged in")
        method = creds.get("method", "unknown")
        echo_info(f"  Method: {method}")

        cookies = creds.get("cookies", {})
        for k, v in cookies.items():
            echo_info(f"  {k}: {redact(v)}")

    def whoami(self) -> dict[str, Any] | None:
        from xueqiu_cli.core.errors import AuthError, APIError, NetworkError

        creds = load_credentials(self.platform)
        if not creds or not creds.get("cookies"):
            echo_error("Not logged in")
            return None

        try:
            info = self.get_user_info(creds)
            return info
        except (AuthError, APIError, NetworkError) as e:
            echo_error(f"Failed to fetch user info: {e}")
            return None

    @staticmethod
    def _parse_cookie_string(raw: str) -> dict[str, str]:
        """Parse a raw cookie header string into a dict."""
        cookies: dict[str, str] = {}
        for pair in raw.split(";"):
            pair = pair.strip()
            if "=" in pair:
                k, v = pair.split("=", 1)
                cookies[k.strip()] = v.strip()
        return cookies
