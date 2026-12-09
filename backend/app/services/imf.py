import httpx

from app.utils.retry import request_with_retry
from app.core.config import settings


BASE_URL = "https://www.imf.org/external/datamapper/api/v1"

IMF_INDICATORS = {
    "debt_to_gdp": "GGXWDG_NGDP",
    "real_gdp_growth": "NGDP_RPCH",
    "government_revenue": "GGR_NGDP",
    "government_balance": "GGXCNL_NGDP",
    "inflation": "PCPIPCH"
}


def get_imf_indicator(
    country_code: str,
    indicator: str
) -> list:

    country_code = country_code.strip().upper()

    if indicator not in IMF_INDICATORS:
        raise ValueError("Unsupported IMF indicator")

    indicator_code = IMF_INDICATORS[indicator]

    url = f"{BASE_URL}/{indicator_code}/{country_code}"

    response = request_with_retry(
        url=url,
        params={},
        timeout=settings.api_timeout,
        max_attempts=settings.api_max_attempts,
        base_delay=settings.api_retry_delay
    )

    response.raise_for_status()

    data = response.json()

    values = (
        data.get("values", {})
        .get(indicator_code, {})
        .get(country_code, {})
    )

    results = [
        {
            "year": int(year),
            "value": float(value)
        }
        for year, value in values.items()
        if value is not None
    ]

    return sorted(
        results,
        key=lambda item: item["year"],
        reverse=True
    )