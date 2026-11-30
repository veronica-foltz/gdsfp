def calculate_stabilizing_balance(
    debt_to_gdp: float,
    interest_rate: float,
    gdp_growth: float
) -> float:

    if debt_to_gdp < 0:
        raise ValueError("Debt cannot be negative")

    if gdp_growth <= -1:
        raise ValueError("GDP growth must be greater than -100%")

    return (
        (interest_rate - gdp_growth)
        / (1 + gdp_growth)
    ) * debt_to_gdp