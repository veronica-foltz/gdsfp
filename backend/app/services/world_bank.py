import httpx
import logging

from app.utils.cache import TTLCache
from app.utils.retry import (
    request_with_retry,
    RETRYABLE_STATUS_CODES
)
from app.core.config import settings
from app.utils.validators import validate_country_code

logger = logging.getLogger(__name__)

BASE_URL = settings.world_bank_base_url

economic_cache = TTLCache(
    ttl=settings.cache_ttl,
    max_size=settings.cache_max_size
)


def get_indicator(
    country_code: str,
    indicator: str
) -> list:

    country_code = validate_country_code(country_code)
    indicator = indicator.strip().upper()

    cache_key = f"{country_code}:{indicator}"

    cached_data = economic_cache.get(cache_key)

    if cached_data is not None:
        logger.debug("Cache hit: %s", cache_key)
        return cached_data

    logger.debug("Cache miss: %s", cache_key)

    url = (
        f"{BASE_URL}/country/"
        f"{country_code}/indicator/{indicator}"
    )

    params = {
        "format": "json",
        "per_page": 100,
        "source": 2
    }

    try:
        response = request_with_retry(
            url=url,
            params=params,
            timeout=settings.api_timeout,
            max_attempts=1,
            base_delay=settings.api_retry_delay
        )

    except (httpx.TransportError, httpx.HTTPStatusError) as error:

        if isinstance(error, httpx.HTTPStatusError):
            if error.response.status_code not in RETRYABLE_STATUS_CODES:
                raise

        logger.warning(
            "World Bank primary request failed for %s. "
            "Attempting fallback.",
            cache_key
        )

        fallback_params = {
            "format": "json",
            "per_page": 100
        }

        response = request_with_retry(
            url=url,
            params=fallback_params,
            timeout=settings.api_timeout,
            max_attempts=settings.api_max_attempts,
            base_delay=settings.api_retry_delay
        )

    data = response.json()

    if not isinstance(data, list) or len(data) < 2:
        return []

    metadata = data[0]

    if not isinstance(metadata, dict):
        raise ValueError("Invalid World Bank metadata")

    if str(metadata.get("sourceid")) != "2":
        raise ValueError("Unexpected World Bank data source")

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
        economic_cache.set(cache_key, results)

    return results


def get_cache_stats() -> dict:
    return economic_cache.stats()


def clear_economic_cache():
    economic_cache.clear()