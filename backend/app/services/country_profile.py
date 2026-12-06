from app.services.world_bank import get_indicator

from app.algorithms.data_alignment import (
    find_latest_common_year,
    align_indicators_by_year
)

from app.algorithms.economic_metrics import (
    calculate_nominal_gdp_growth
)

from app.services.concurrent_data import (
    fetch_indicators_concurrently
)

from app.core.config import settings

PROFILE_INDICATORS = {
    "gdp": "NY.GDP.MKTP.CD",
    "real_gdp_growth": "NY.GDP.MKTP.KD.ZG",
    "gdp_deflator": "NY.GDP.DEFL.KD.ZG",
    "debt_to_gdp": "GC.DOD.TOTL.GD.ZS",
    "revenue_to_gdp": "GC.REV.XGRT.GD.ZS",
    "population": "SP.POP.TOTL"
}

def get_country_indicators(
    country_code: str
) -> dict:

    return fetch_indicators_concurrently(
        country_code=country_code,
        indicators=PROFILE_INDICATORS,
        max_workers=settings.max_workers
    )

    return indicators

def build_country_profile(country_code: str) -> dict:

    indicators = get_country_indicators(country_code)

    required_indicators = {
        name: records
        for name, records in indicators.items()
        if name != "population"
    }

    year = find_latest_common_year(required_indicators)

    if year is None:
        raise ValueError(
            "No common reporting year available"
        )

    aligned = align_indicators_by_year(
        indicators,
        year
    )

    real_growth = aligned["real_gdp_growth"] / 100
    deflator = aligned["gdp_deflator"] / 100

    nominal_growth = calculate_nominal_gdp_growth(
        real_growth,
        deflator
    )

    return {
        "country_code": country_code.upper(),
        "year": year,
        "gdp": aligned["gdp"],
        "real_gdp_growth": real_growth,
        "gdp_deflator": deflator,
        "nominal_gdp_growth": nominal_growth,
        "debt_to_gdp": aligned["debt_to_gdp"] / 100,
        "revenue_to_gdp": aligned["revenue_to_gdp"] / 100,
        "population": aligned["population"],
        "source": "World Bank"
    }