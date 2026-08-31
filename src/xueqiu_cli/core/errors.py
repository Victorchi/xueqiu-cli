"""Unified error taxonomy with stable exit codes."""

from __future__ import annotations

import sys
from typing import NoReturn

import click


# ── Exit codes ──────────────────────────────────────────
EXIT_OK = 0
EXIT_AUTH = 10
EXIT_RATE_LIMIT = 11
EXIT_API = 12
EXIT_SIGNATURE = 13
EXIT_NETWORK = 14
EXIT_USAGE = 2


class SocialCLIError(click.ClickException):
    """Base for all Social CLI errors."""

    exit_code: int = EXIT_API

    def __init__(self, message: str, *, hint: str | None = None) -> None:
        super().__init__(message)
        self.hint = hint

    def format_message(self) -> str:
        parts = [self.message]
        if self.hint:
            parts.append(f"Hint: {self.hint}")
        return "\n".join(parts)

    def show(self, file=None) -> None:
        file = file or sys.stderr
        click.echo(click.style(f"Error: {self.format_message()}", fg="red"), file=file)


class AuthError(SocialCLIError):
    """Authentication failure — expired session, missing credentials."""

    exit_code = EXIT_AUTH

    def __init__(self, message: str = "Not logged in or session expired") -> None:
        super().__init__(message, hint="Run `<platform> auth login` to authenticate")


class RateLimitError(SocialCLIError):
    """Hit platform rate limit — back off."""

    exit_code = EXIT_RATE_LIMIT

    def __init__(self, message: str = "Rate limited by platform", *, retry_after: float | None = None) -> None:
        hint = f"Retry after {retry_after:.0f}s" if retry_after else "Wait and retry"
        super().__init__(message, hint=hint)
        self.retry_after = retry_after


class APIError(SocialCLIError):
    """Unexpected API response — status code, schema drift, HTML instead of JSON."""

    exit_code = EXIT_API

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        response_body: str | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body


class SignatureError(SocialCLIError):
    """Signature computation failure — typically x-zse-96 on Zhihu."""

    exit_code = EXIT_SIGNATURE

    def __init__(self, message: str = "Signature computation failed") -> None:
        super().__init__(message, hint="Signature algorithm may need updating")


class NetworkError(SocialCLIError):
    """Network-level failure — DNS, timeout, connection refused."""

    exit_code = EXIT_NETWORK


def die(message: str, *, exit_code: int = 1) -> NoReturn:
    """Print error to stderr and exit."""
    click.echo(click.style(f"Error: {message}", fg="red"), err=True)
    sys.exit(exit_code)
