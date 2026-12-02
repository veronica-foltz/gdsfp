from app.algorithms.debt_dynamics import forecast_debt

from app.algorithms.fiscal_stress import find_threshold_year

from app.algorithms.debt_stabilization import (
    calculate_stabilizing_balance
)


def analyze_scenario(
    initial_debt: float,
    interest_rate: float,
    gdp_growth: float,
    primary_balance: float,
    start_year: int,
    years: int,
    stress_threshold: float = 2.0
) -> dict:

    projections = forecast_debt(
        initial_debt,
        interest_rate,
        gdp_growth,
        primary_balance,
        start_year,
        years
    )

    stabilizing_balance = calculate_stabilizing_balance(
        initial_debt,
        interest_rate,
        gdp_growth
    )

    return {
        "projections": projections,
        "final_debt_to_gdp": projections[-1]["debt_to_gdp"],
        "threshold_year": find_threshold_year(
            projections,
            stress_threshold
        ),
        "stabilizing_balance": stabilizing_balance,
        "fiscal_adjustment_required": max(
            0,
            stabilizing_balance - primary_balance
        )
    }

def compare_scenarios(
    initial_debt: float,
    start_year: int,
    years: int,
    scenarios: dict,
    stress_threshold: float = 2.0
) -> dict:

    results = {}

    for name, assumptions in scenarios.items():

        results[name] = analyze_scenario(
            initial_debt=initial_debt,
            interest_rate=assumptions["interest_rate"],
            gdp_growth=assumptions["gdp_growth"],
            primary_balance=assumptions["primary_balance"],
            start_year=start_year,
            years=years,
            stress_threshold=stress_threshold
        )

    return results