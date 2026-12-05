import math

from app.algorithms.debt_dynamics import (
    forecast_debt
)

from app.algorithms.forecast_errors import (
    calculate_forecast_errors
)


def backtest_debt_forecast(
    historical_debt: list,
    interest_rate: float,
    gdp_growth: float,
    primary_balance: float,
    start_year: int,
    end_year: int
) -> dict:

    if start_year >= end_year:

        raise ValueError(
            "End year must exceed start year"
        )

    if not historical_debt:

        raise ValueError(
            "Historical debt data cannot be empty"
        )

    assumptions = [
        interest_rate,
        gdp_growth,
        primary_balance
    ]

    if not all(
        math.isfinite(value)
        for value in assumptions
    ):
        raise ValueError(
            "Economic assumptions must be finite"
        )

    if interest_rate < 0:

        raise ValueError(
            "Interest rate cannot be negative"
        )

    if gdp_growth <= -1:

        raise ValueError(
            "GDP growth must exceed -100%"
        )

    actual_by_year = {}

    for record in historical_debt:

        year = record["year"]
        value = record["debt_to_gdp"]

        if not math.isfinite(value) or value < 0:

            raise ValueError(
                "Invalid historical debt value"
            )

        if year in actual_by_year:

            raise ValueError(
                f"Duplicate historical year: {year}"
            )

        actual_by_year[year] = value

    if start_year not in actual_by_year:

        raise ValueError(
            "Initial historical debt is unavailable"
        )

    initial_debt = actual_by_year[start_year]

    projections = forecast_debt(
        initial_debt=initial_debt,
        interest_rate=interest_rate,
        gdp_growth=gdp_growth,
        primary_balance=primary_balance,
        start_year=start_year,
        years=end_year - start_year
    )

    comparisons = []

    for projection in projections:

        year = projection["year"]

        if year == start_year:

            continue

        if year not in actual_by_year:

            continue

        actual = actual_by_year[year]

        predicted = projection["debt_to_gdp"]

        comparisons.append({
            "year": year,
            "actual": actual,
            "predicted": predicted,
            "error": predicted - actual,
            "absolute_error": abs(
                predicted - actual
            )
        })

    if not comparisons:

        raise ValueError(
            "No matching historical observations"
        )

    actual_values = [
        record["actual"]
        for record in comparisons
    ]

    predicted_values = [
        record["predicted"]
        for record in comparisons
    ]

    metrics = calculate_forecast_errors(
        actual_values,
        predicted_values
    )

    return {
        "start_year": start_year,
        "end_year": end_year,
        "initial_debt_to_gdp": initial_debt,
        "evaluated_years": len(comparisons),
        "missing_years": (
            end_year - start_year
            - len(comparisons)
        ),
        "assumptions": {
            "interest_rate": interest_rate,
            "gdp_growth": gdp_growth,
            "primary_balance": primary_balance
        },
        "metrics": metrics,
        "comparisons": comparisons
    }