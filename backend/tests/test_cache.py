from unittest.mock import patch

import pytest

from app.utils.cache import TTLCache


def test_cache_set_and_get():

    cache = TTLCache()

    cache.set("USA", 1.25)

    assert cache.get("USA") == 1.25


def test_cache_miss():

    cache = TTLCache()

    assert cache.get("USA") is None


def test_cache_expiration():

    cache = TTLCache(ttl=10)

    with patch(
        "app.utils.cache.time.monotonic",
        return_value=100
    ):
        cache.set("USA", 1.25)

    with patch(
        "app.utils.cache.time.monotonic",
        return_value=111
    ):
        assert cache.get("USA") is None


def test_lru_eviction():

    cache = TTLCache(max_size=2)

    cache.set("USA", 1.25)
    cache.set("JPN", 2.40)

    cache.get("USA")

    cache.set("DEU", 0.65)

    assert cache.get("JPN") is None
    assert cache.get("USA") == 1.25
    assert cache.get("DEU") == 0.65


def test_cache_data_integrity():

    cache = TTLCache()

    cache.set("USA", {"debt": 1.25})

    result = cache.get("USA")

    result["debt"] = 999

    assert cache.get("USA")["debt"] == 1.25


def test_cache_statistics():

    cache = TTLCache()

    cache.set("USA", 1.25)

    cache.get("USA")
    cache.get("JPN")

    stats = cache.stats()

    assert stats["hits"] == 1
    assert stats["misses"] == 1
    assert stats["hit_rate"] == 0.5


def test_cache_clear():

    cache = TTLCache()

    cache.set("USA", 1.25)

    cache.clear()

    assert cache.stats()["size"] == 0


def test_invalid_cache_configuration():

    with pytest.raises(ValueError):

        TTLCache(ttl=0)

    with pytest.raises(ValueError):

        TTLCache(max_size=0)