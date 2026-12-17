from __future__ import annotations

import threading
import time
from collections import OrderedDict, deque


class SlidingWindowLimiter:
    """Small per-process limiter; production deployments should also rate-limit at the edge."""

    def __init__(self, limit: int, window_seconds: int, max_keys: int = 20_000) -> None:
        self.limit = limit
        self.window_seconds = window_seconds
        self.max_keys = max_keys
        self._attempts: OrderedDict[str, deque[float]] = OrderedDict()
        self._lock = threading.Lock()

    def check(self, key: str) -> tuple[bool, int]:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            attempts = self._attempts.pop(key, deque())
            while attempts and attempts[0] <= cutoff:
                attempts.popleft()
            if len(attempts) >= self.limit:
                retry_after = max(1, int(self.window_seconds - (now - attempts[0])))
                self._attempts[key] = attempts
                return False, retry_after
            attempts.append(now)
            self._attempts[key] = attempts
            while len(self._attempts) > self.max_keys:
                self._attempts.popitem(last=False)
            return True, 0

    def clear(self, key: str) -> None:
        with self._lock:
            self._attempts.pop(key, None)
