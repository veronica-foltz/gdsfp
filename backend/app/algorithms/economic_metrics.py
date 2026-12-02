def calculate_nominal_gdp_growth(
    real_gdp_growth: float,
    gdp_deflator: float
) -> float:

    if real_gdp_growth <= -1:
        raise ValueError("Real GDP growth must exceed -100%")

    if gdp_deflator <= -1:
        raise ValueError("GDP deflator growth must exceed -100%")

    return (
        (1 + real_gdp_growth)
        * (1 + gdp_deflator)
    ) - 1