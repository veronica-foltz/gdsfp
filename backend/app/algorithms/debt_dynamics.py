def calculate_next_year_debt(
    debt_to_gdp: float,
    interest_rate: float,
    gdp_growth: float,
    primary_balance: float
) -> float:
    """
    Calculate the projected debt-to-GDP ratio
    for the following year.

    All inputs are expressed as decimals.
    Positive primary balance represents a surplus.
    Negative primary balance represents a deficit.
    """

    if gdp_growth <= -1:
        raise ValueError("GDP growth must be greater than -100%")

    next_year_debt = (
        (1 + interest_rate) / (1 + gdp_growth)
    ) * debt_to_gdp - primary_balance

    return next_year_debt