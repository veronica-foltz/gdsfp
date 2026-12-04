from app.services.world_bank import get_indicator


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

    country_code = country_code.upper()

    historical_data = {}

    for name, indicator in HISTORICAL_INDICATORS.items():

        records = get_indicator(
            country_code,
            indicator
        )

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