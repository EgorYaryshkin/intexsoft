import pytest
from cache import TTLCache


class FakeClock:
    def __init__(self, start: float = 100.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


def test_set_and_get_before_expiration():
    clock = FakeClock()
    cache = TTLCache(time_func=clock)
    cache.set("session_1", "user_42", ttl=10.0)
    clock.advance(9.9)
    assert cache.get("session_1") == "user_42"


def test_get_returns_none_after_expiration():
    clock = FakeClock()
    cache = TTLCache(time_func=clock)
    cache.set("token", "abc123", ttl=5.0)
    clock.advance(5.0)
    assert cache.get("token") is None


def test_get_missing_key():
    cache = TTLCache()
    assert cache.get("unknown") is None


def test_set_invalid_ttl_raises():
    cache = TTLCache()
    with pytest.raises(ValueError, match="ttl must be > 0"):
        cache.set("key", "value", ttl=0)
    with pytest.raises(ValueError, match="ttl must be > 0"):
        cache.set("key", "value", ttl=-3.5)


def test_expire_removes_only_expired_items():
    clock = FakeClock()
    cache = TTLCache(time_func=clock)
    cache.set("short", "v1", ttl=3.0)
    cache.set("medium", "v2", ttl=5.0)
    cache.set("long", "v3", ttl=15.0)
    clock.advance(6.0)
    removed = cache.expire()
    assert removed == 2
    assert cache.get("short") is None
    assert cache.get("medium") is None
    assert cache.get("long") == "v3"
    assert cache.size() == 1


def test_overwrite_key_updates_value_and_ttl():
    clock = FakeClock()
    cache = TTLCache(time_func=clock)
    cache.set("item", "old", ttl=4.0)
    clock.advance(3.0)
    cache.set("item", "new", ttl=10.0)
    clock.advance(5.0)
    assert cache.get("item") == "new"
