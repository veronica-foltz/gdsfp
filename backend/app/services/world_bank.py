import httpx

from app.utils.cache import TTLCache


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

        return cached_data

    url = (
        f"{BASE_URL}/country/"
        f"{country_code}/indicator/{indicator}"
    )

    params = {
        "format": "json",
        "per_page": 100
    }

    response = httpx.get(
        url,
        params=params,
        timeout=15.0
    )

    response.raise_for_status()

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