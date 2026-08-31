"""Token-bucket rate limiter with per-host, per-operation configuration."""

from __future__ import annotations

import time
import threading
from dataclasses import dataclass, field


@dataclass
class BucketConfig:
    """Configuration for a single rate-limit bucket."""
    rate: float  # tokens per second
    capacity: float  # max burst

    tokens: float = field(init=False)
    last_refill: float = field(init=False)
    lock: threading.Lock = field(init=False, default_factory=threading.Lock)

    def __post_init__(self) -> None:
        self.tokens = self.capacity
        self.last_refill = time.monotonic()


class RateLimiter:
    """Simple token-bucket rate limiter supporting multiple named buckets."""

    def __init__(self) -> None:
        self._buckets: dict[str, BucketConfig] = {}

    def add_bucket(self, name: str, rate: float, capacity: float = 1.0) -> None:
        self._buckets[name] = BucketConfig(rate=rate, capacity=capacity)

    def acquire(self, bucket_name: str) -> None:
        """Block until a token is available in the named bucket."""
        bucket = self._buckets.get(bucket_name)
        if bucket is None:
            return

        while True:
            with bucket.lock:
                now = time.monotonic()
                elapsed = now - bucket.last_refill
                bucket.tokens = min(bucket.capacity, bucket.tokens + elapsed * bucket.rate)
                bucket.last_refill = now

                if bucket.tokens >= 1.0:
                    bucket.tokens -= 1.0
                    return

                wait = (1.0 - bucket.tokens) / bucket.rate

            time.sleep(wait)

    def try_acquire(self, bucket_name: str) -> bool:
        """Try to acquire a token without blocking. Returns True if acquired."""
        bucket = self._buckets.get(bucket_name)
        if bucket is None:
            return True

        with bucket.lock:
            now = time.monotonic()
            elapsed = now - bucket.last_refill
            bucket.tokens = min(bucket.capacity, bucket.tokens + elapsed * bucket.rate)
            bucket.last_refill = now

            if bucket.tokens >= 1.0:
                bucket.tokens -= 1.0
                return True
            return False


# ── Default limiters ────────────────────────────────────

_zhihu_limiter = RateLimiter()
_zhihu_limiter.add_bucket("read", rate=0.5, capacity=2.0)   # 1 req / 2s
_zhihu_limiter.add_bucket("write", rate=0.1, capacity=1.0)  # 1 req / 10s

_xueqiu_limiter = RateLimiter()
_xueqiu_limiter.add_bucket("read", rate=1.0, capacity=3.0)  # 1 req / 1s
_xueqiu_limiter.add_bucket("write", rate=0.2, capacity=1.0)  # 1 req / 5s


def get_limiter(platform: str) -> RateLimiter:
    if platform == "zhihu":
        return _zhihu_limiter
    elif platform == "xueqiu":
        return _xueqiu_limiter
    raise ValueError(f"Unknown platform: {platform}")
