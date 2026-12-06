import httpx

from app.utils.cache import TTLCache

import logging

from app.utils.retry import request_with_retry

logger = logging.getLogger(__name__)

BASE_URL = "https://api.worldbank.org/v2"


economic_cache = TTLCache(
    ttl=3600,
    max_size=256
)


def get_indicator(
    country_code: str,
    indicator: str
):

    country_code = country_code.strip().upper()

    indicator = indicator.strip().upper()

    cache_key = f"{country_code}:{indicator}"

    cached_data = economic_cache.get(cache_key)

    if cached_data is not None:
            
            logger.debug(
            "Cache hit: %s",
            cache_key
            )
            
            logger.debug(
            "Cache miss: %s",
            cache_key
            )

    return cached_data


    url = (
        f"{BASE_URL}/country/"
        f"{country_code}/indicator/{indicator}"
    )

    params = {
        "format": "json",
        "per_page": 100
    }

    response = request_with_retry(
        url=url,
        params=params,
        timeout=15.0,
        max_attempts=3,
        base_delay=1.0
    )

    data = response.json()

    if not isinstance(data, list) or len(data) < 2:

        return []

    records = data[1] or []

    results = []

    for record in records:

        if record["value"] is not None:

            results.append({
                "year": int(record["date"]),
                "value": record["value"]
            })

    results = sorted(
        results,
        key=lambda item: item["year"],
        reverse=True
    )

    if results:

        economic_cache.set(
            cache_key,
            results
        )

    return results


def get_cache_stats() -> dict:

    return economic_cache.stats()


def clear_economic_cache():

    economic_cache.clear()