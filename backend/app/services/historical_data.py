from app.services.concurrent_data import (
    fetch_indicators_concurrently
)

from app.core.config import settings


HISTORICAL_INDICATORS = {
    "real_gdp_growth": "NY.GDP.MKTP.KD.ZG",
    "gdp_deflator": "NY.GDP.DEFL.KD.ZG",
    "debt_to_gdp": "GC.DOD.TOTL.GD.ZS",
    "revenue_to_gdp": "GC.REV.XGRT.GD.ZS"
}


def get_historical_data(
    country_code: str,
    start_year: int,
    end_year: int
) -> dict:

    if start_year > end_year:

        raise ValueError(
            "Start year cannot exceed end year"
        )

    indicators = fetch_indicators_concurrently(
        country_code=country_code,
        indicators=HISTORICAL_INDICATORS,
        max_workers=settings.max_workers
    )

    historical_data = {}

    for name, records in indicators.items():

        filtered_records = [
            record
            for record in records
            if start_year <= record["year"] <= end_year
        ]

        historical_data[name] = sorted(
            filtered_records,
            key=lambda record: record["year"]
        )

    return historical_data