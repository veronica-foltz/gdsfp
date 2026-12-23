"""Retrieve only the economic inputs required by the debt comparison model."""

import logging
from concurrent.futures import ThreadPoolExecutor

import httpx

from app.algorithms.data_alignment import align_indicators_by_year, find_latest_common_year
from app.algorithms.economic_metrics import calculate_nominal_gdp_growth
from app.services.concurrent_data import fetch_indicators_concurrently
from app.services.country_profile import PROFILE_INDICATORS
from app.core.config import settings

logger = logging.getLogger(__name__)

COMPARISON_INDICATORS = {
    name: PROFILE_INDICATORS[name]
    for name in ("debt_to_gdp", "real_gdp_growth", "gdp_deflator")
}


def build_comparison_profile(country_code: str) -> dict:
    # GDP level, revenue and population are not inputs to the debt forecast.
    # All three inputs that are used must still refer to the same year.
    indicators = fetch_indicators_concurrently(
        country_code=country_code,
        indicators=COMPARISON_INDICATORS,
        max_workers=min(settings.max_workers, len(COMPARISON_INDICATORS)),
    )
    year = find_latest_common_year(indicators)
    if year is None:
        raise ValueError("No common reporting year for debt and GDP growth data")

    aligned = align_indicators_by_year(indicators, year)
    return {
        "country_code": country_code,
        "year": year,
        "debt_to_gdp": aligned["debt_to_gdp"] / 100,
        "nominal_gdp_growth": calculate_nominal_gdp_growth(
            aligned["real_gdp_growth"] / 100,
            aligned["gdp_deflator"] / 100,
        ),
    }


def get_country_profiles(country_codes: list) -> dict:
    if not country_codes:
        raise ValueError("At least one country is required")

    unique_codes = list(dict.fromkeys(code.strip().upper() for code in country_codes))
    if len(unique_codes) > 10:
        raise ValueError("A maximum of 10 countries is allowed")

    profiles = {}
    errors = {}

    # Bounded concurrency avoids serial network delays without creating an
    # unbounded number of upstream requests. Keep results in input order.
    with ThreadPoolExecutor(max_workers=min(3, len(unique_codes))) as executor:
        futures = {
            code: executor.submit(build_comparison_profile, code)
            for code in unique_codes
        }
        for code, future in futures.items():
            try:
                profiles[code] = future.result()
            except httpx.TimeoutException:
                errors[code] = "World Bank API timed out"
            except httpx.HTTPError:
                errors[code] = "World Bank API request failed"
            except ValueError as error:
                errors[code] = str(error)
            except (TypeError, KeyError):
                logger.warning("Invalid World Bank data for %s", code, exc_info=True)
                errors[code] = "World Bank returned invalid economic data"

    return {
        "requested_countries": len(unique_codes),
        "successful_countries": len(profiles),
        "failed_countries": len(errors),
        "profiles": profiles,
        "errors": errors,
    }
