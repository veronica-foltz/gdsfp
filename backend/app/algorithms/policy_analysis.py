from app.algorithms.scenario_analysis import analyze_scenario


def compare_policy(
    initial_debt: float,
    interest_rate: float,
    gdp_growth: float,
    primary_balance: float,
    start_year: int,
    years: int,
    interest_rate_change: float = 0,
    gdp_growth_change: float = 0,
    primary_balance_change: float = 0,
    stress_threshold: float = 2.0
) -> dict:

    adjusted_rate = interest_rate + interest_rate_change
    adjusted_growth = gdp_growth + gdp_growth_change
    adjusted_balance = primary_balance + primary_balance_change

    if adjusted_rate < 0:
        raise ValueError("Adjusted interest rate cannot be negative")

    if adjusted_growth <= -1:
        raise ValueError("Adjusted GDP growth must exceed -100%")

    baseline = analyze_scenario(
        initial_debt,
        interest_rate,
        gdp_growth,
        primary_balance,
        start_year,
        years,
        stress_threshold
    )

    policy = analyze_scenario(
        initial_debt,
        adjusted_rate,
        adjusted_growth,
        adjusted_balance,
        start_year,
        years,
        stress_threshold
    )

    debt_reduction = (
        baseline["final_debt_to_gdp"]
        - policy["final_debt_to_gdp"]
    )

    return {
        "baseline": baseline,
        "policy": policy,
        "debt_reduction": debt_reduction
    }