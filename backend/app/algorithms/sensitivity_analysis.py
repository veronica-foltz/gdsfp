from app.algorithms.debt_dynamics import forecast_debt


def calculate_sensitivity(
    initial_debt: float,
    interest_rate: float,
    gdp_growth: float,
    primary_balance: float,
    start_year: int,
    years: int,
    change: float = 0.01
) -> dict:

    if change <= 0:
        raise ValueError("Change must be positive")

    assumptions = {
        "interest_rate": interest_rate,
        "gdp_growth": gdp_growth,
        "primary_balance": primary_balance
    }

    baseline = forecast_debt(
        initial_debt=initial_debt,
        start_year=start_year,
        years=years,
        **assumptions
    )[-1]["debt_to_gdp"]

    results = {}

    for variable in assumptions:

        adjusted = assumptions.copy()

        adjusted[variable] += change

        projected = forecast_debt(
            initial_debt=initial_debt,
            start_year=start_year,
            years=years,
            **adjusted
        )[-1]["debt_to_gdp"]

        difference = projected - baseline

        results[variable] = {
            "baseline": baseline,
            "adjusted": projected,
            "difference": difference,
            "sensitivity": difference / change
        }

    return results