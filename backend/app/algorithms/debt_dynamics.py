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

def forecast_debt(
    initial_debt: float,
    interest_rate: float,
    gdp_growth: float,
    primary_balance: float,
    start_year: int,
    years: int
) -> list:
    """
    Forecast debt-to-GDP ratios over multiple years
    using iterative debt dynamics calculations.
    """

    if years < 1:
        raise ValueError("Forecast period must be at least one year")

    projections = []
    current_debt = initial_debt

    projections.append({
        "year": start_year,
        "debt_to_gdp": current_debt
    })

    for year in range(1, years + 1):

        current_debt = calculate_next_year_debt(
            current_debt,
            interest_rate,
            gdp_growth,
            primary_balance
        )

        projections.append({
            "year": start_year + year,
            "debt_to_gdp": current_debt
        })

    return projections