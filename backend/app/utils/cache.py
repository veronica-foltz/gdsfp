import time

from collections import OrderedDict
from threading import Lock
from copy import deepcopy
from typing import Any


class TTLCache:

    def __init__(
        self,
        ttl: int = 3600,
        max_size: int = 256
    ):

        if ttl <= 0:
            raise ValueError("TTL must be positive")

        if max_size <= 0:
            raise ValueError(
                "Maximum cache size must be positive"
            )

        self.ttl = ttl
        self.max_size = max_size

        self._cache = OrderedDict()

        self._lock = Lock()

        self._hits = 0
        self._misses = 0
        self._evictions = 0

    def get(self, key: str) -> Any:

        with self._lock:

            if key not in self._cache:

                self._misses += 1

                return None

            value, expires_at = self._cache[key]

            if time.monotonic() >= expires_at:

                del self._cache[key]

                self._misses += 1

                return None

            self._cache.move_to_end(key)

            self._hits += 1

            return deepcopy(value)

    def set(self, key: str, value: Any):

        with self._lock:

            now = time.monotonic()

            expired_keys = [
                existing_key
                for existing_key, (_, expires_at)
                in self._cache.items()
                if now >= expires_at
            ]

            for expired_key in expired_keys:

                del self._cache[expired_key]

            self._cache[key] = (
                deepcopy(value),
                now + self.ttl
            )

            self._cache.move_to_end(key)

            while len(self._cache) > self.max_size:

                self._cache.popitem(last=False)

                self._evictions += 1

    def delete(self, key: str):

        with self._lock:

            self._cache.pop(key, None)

    def clear(self):

        with self._lock:

            self._cache.clear()

    def stats(self) -> dict:

        with self._lock:

            total_requests = (
                self._hits + self._misses
            )

            hit_rate = (
                self._hits / total_requests
                if total_requests > 0
                else 0.0
            )

            return {
                "size": len(self._cache),
                "max_size": self.max_size,
                "ttl": self.ttl,
                "hits": self._hits,
                "misses": self._misses,
                "evictions": self._evictions,
                "hit_rate": hit_rate
            }