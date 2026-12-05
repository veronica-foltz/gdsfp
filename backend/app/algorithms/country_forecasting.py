import math

from app.algorithms.scenario_analysis import (
    analyze_scenario
)


def compare_country_forecasts(
    profiles: dict,
    assumptions: dict,
    years: int,
    stress_threshold: float = 2.0
) -> dict:

    if not profiles:
        raise ValueError(
            "At least one country profile is required"
        )

    if years < 1 or years > 100:
        raise ValueError(
            "Forecast years must be between 1 and 100"
        )

    if (
        not math.isfinite(stress_threshold)
        or stress_threshold <= 0
    ):
        raise ValueError(
            "Stress threshold must be finite and positive"
        )

    forecasts = {}

    errors = {}

    for country_code, profile in profiles.items():

        if country_code not in assumptions:

            errors[country_code] = (
                "Missing economic assumptions"
            )

            continue

        country_assumptions = assumptions[
            country_code
        ]

        try:

            interest_rate = country_assumptions[
                "interest_rate"
            ]

            primary_balance = country_assumptions[
                "primary_balance"
            ]

            if (
                not math.isfinite(interest_rate)
                or interest_rate < 0
            ):
                raise ValueError(
                    "Invalid interest rate"
                )

            if not math.isfinite(primary_balance):
                raise ValueError(
                    "Invalid primary balance"
                )

            result = analyze_scenario(
                initial_debt=profile["debt_to_gdp"],
                interest_rate=interest_rate,
                gdp_growth=profile["nominal_gdp_growth"],
                primary_balance=primary_balance,
                start_year=profile["year"],
                years=years,
                stress_threshold=stress_threshold
            )

            forecasts[country_code] = {
                "country_code": country_code,
                "start_year": profile["year"],
                "initial_debt_to_gdp": profile["debt_to_gdp"],
                "nominal_gdp_growth": profile["nominal_gdp_growth"],
                "interest_rate": interest_rate,
                "primary_balance": primary_balance,
                **result
            }

        except (ValueError, KeyError) as error:

            errors[country_code] = str(error)

    return {
        "successful_countries": len(forecasts),
        "failed_countries": len(errors),
        "forecasts": forecasts,
        "errors": errors
    }