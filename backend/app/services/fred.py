import csv
import io
import math

from app.utils.retry import request_with_retry
from app.core.config import settings


BASE_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv"

FRED_INDICATORS = {
    "debt_to_gdp": "GFDEGDQ188S",
    "total_debt": "GFDEBTN",
    "gdp": "GDP",
    "real_gdp": "GDPC1",
    "interest_rate": "FEDFUNDS",
    "treasury_yield": "DGS10",
    "unemployment": "UNRATE",
    "consumer_prices": "CPIAUCSL"
}


def get_fred_indicator(indicator: str) -> list:

    if indicator not in FRED_INDICATORS:
        raise ValueError("Unsupported FRED indicator")

    series_id = FRED_INDICATORS[indicator]

    response = request_with_retry(
        url=BASE_URL,
        params={"id": series_id},
        timeout=settings.api_timeout,
        max_attempts=settings.api_max_attempts,
        base_delay=settings.api_retry_delay
    )

    response.raise_for_status()

    reader = csv.DictReader(
        io.StringIO(response.text)
    )

    results = []

    for row in reader:

        date = (
            row.get("observation_date")
            or row.get("DATE")
        )

        value = row.get(series_id)

        if not date or value in (None, "", "."):
            continue

        try:
            numeric_value = float(value)
        except ValueError:
            continue

        if not math.isfinite(numeric_value):
            continue

        results.append({
            "date": date,
            "value": numeric_value
        })

    return sorted(
        results,
        key=lambda item: item["date"],
        reverse=True
    )