"""Xueqiu symbol normalization — SH/SZ/US/HK conventions."""

from __future__ import annotations

import re

_SYMBOL_ALIASES: dict[str, str] = {
    "上证指数": "SH000001",
    "上证综指": "SH000001",
    "深证成指": "SZ399001",
    "创业板指": "SZ399006",
    "科创50": "SH000688",
    "沪深300": "SH000300",
    "中证500": "SH000905",
    "上证50": "SH000016",
    "深证100": "SZ399330",
    "恒生指数": "HSI",
    "道指": "DJI",
    "标普500": ".INX",
    "纳指": ".IXIC",
}


def _normalize_cn_listing(raw: str) -> str:
    s = raw.strip().upper()
    s = s.replace("Ａ", "A")
    # Explicit exchange prefixes
    if re.match(r"^(SH|SZ)[\dA-Z.]+$", s):
        return s
    # dot-style e.g. 600519.SH (swap to SH600519)
    m = re.match(r"^(\d{6})\.(SH|SZ)$", s)
    if m:
        return f"{m.group(2)}{m.group(1)}"
    # six-digit A-share / fund style
    if re.fullmatch(r"\d{6}", s):
        if s.startswith(("5", "6", "9")):
            return f"SH{s}"
        if s.startswith(("0", "1", "2", "3")):
            return f"SZ{s}"
        return f"SH{s}"
    # HK: 00700 or 700 -> 00700 (Xueqiu often uses bare 5-digit)
    if re.fullmatch(r"\d{5}", s) or re.fullmatch(r"\d{4,5}", s):
        return s.zfill(5)[-5:] if len(s) <= 5 else s
    return s


def normalize(symbol: str) -> str:
    """Convert user input to Xueqiu `symbol` query format."""
    s0 = symbol.strip()
    if not s0:
        return s0
    if s0 in _SYMBOL_ALIASES:
        return _SYMBOL_ALIASES[s0]

    s = s0.upper()
    # US tickers: letters, optional exchange suffix
    if re.fullmatch(r"[A-Z.]{1,15}", s) and not re.fullmatch(r"\d+", s):
        return s
    if s.endswith((".O", ".N", ".NASDAQ", ".NYSE", ".AMEX")):
        return s
    # HK with prefix
    if s.startswith("HK") and len(s) > 2:
        rest = s[2:]
        return rest.zfill(5)[-5:] if rest.isdigit() else rest
    if s.startswith(("SH", "SZ")) and len(s) > 2:
        return s
    return _normalize_cn_listing(s0 if s0.lower() != s0 else s)
