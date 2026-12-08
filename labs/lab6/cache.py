import time
from typing import Any, Callable, Dict, Optional, Tuple

VERSION = "1.0.0"


class TTLCache:
    def __init__(self, time_func: Callable[[], float] = time.monotonic) -> None:
        self._time = time_func
        self._storage: Dict[str, Tuple[Any, float]] = {}

    def set(self, key: str, value: Any, ttl: float) -> None:
        if ttl <= 0:
            raise ValueError("ttl must be > 0")
        expires_at = self._time() + ttl
        self._storage[key] = (value, expires_at)

    def get(self, key: str) -> Optional[Any]:
        item = self._storage.get(key)
        if item is None:
            return None
        value, expires_at = item
        if self._time() >= expires_at:
            del self._storage[key]
            return None
        return value

    def expire(self) -> int:
        now = self._time()
        expired_keys = [
            key for key, (_, expires_at) in self._storage.items() if now >= expires_at
        ]
        for key in expired_keys:
            del self._storage[key]
        return len(expired_keys)

    def size(self) -> int:
        self.expire()
        return len(self._storage)
