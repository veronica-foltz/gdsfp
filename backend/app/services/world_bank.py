import httpx


BASE_URL = "https://api.worldbank.org/v2"


def get_indicator(country_code: str, indicator: str):

    url = (
        f"{BASE_URL}/country/{country_code}"
        f"/indicator/{indicator}"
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

    return sorted(
        results,
        key=lambda item: item["year"],
        reverse=True
    )