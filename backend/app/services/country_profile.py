from app.services.world_bank import get_indicator


PROFILE_INDICATORS = {
    "gdp": "NY.GDP.MKTP.CD",
    "real_gdp_growth": "NY.GDP.MKTP.KD.ZG",
    "gdp_deflator": "NY.GDP.DEFL.KD.ZG",
    "debt_to_gdp": "GC.DOD.TOTL.GD.ZS",
    "revenue_to_gdp": "GC.REV.XGRT.GD.ZS",
    "population": "SP.POP.TOTL"
}


def get_country_indicators(country_code: str) -> dict:

    country_code = country_code.upper()

    indicators = {}

    for name, code in PROFILE_INDICATORS.items():

        indicators[name] = get_indicator(
            country_code,
            code
        )

    return indicators