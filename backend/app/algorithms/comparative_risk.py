def calculate_comparative_metrics(
    forecast: dict
) -> dict:

    initial_debt = forecast[
        "initial_debt_to_gdp"
    ]

    final_debt = forecast[
        "final_debt_to_gdp"
    ]

    debt_change = final_debt - initial_debt

    relative_debt_change = None

    if initial_debt > 0:

        relative_debt_change = (
            debt_change / initial_debt
        )

    interest_growth_differential = (
        forecast["interest_rate"]
        - forecast["nominal_gdp_growth"]
    )

    if abs(debt_change) < 1e-9:

        debt_direction = "stable"

    elif debt_change > 0:

        debt_direction = "increasing"

    else:

        debt_direction = "decreasing"

    threshold_year = forecast[
        "threshold_year"
    ]

    years_to_threshold = None

    if threshold_year is not None:

        years_to_threshold = (
            threshold_year
            - forecast["start_year"]
        )

    return {
        "country_code": forecast["country_code"],
        "start_year": forecast["start_year"],
        "initial_debt_to_gdp": initial_debt,
        "final_debt_to_gdp": final_debt,
        "debt_change": debt_change,
        "relative_debt_change": relative_debt_change,
        "interest_growth_differential": interest_growth_differential,
        "stabilizing_balance": forecast["stabilizing_balance"],
        "fiscal_adjustment_required": forecast["fiscal_adjustment_required"],
        "debt_direction": debt_direction,
        "threshold_year": threshold_year,
        "years_to_threshold": years_to_threshold
    }

def rank_countries(
    forecasts: dict,
    metric: str = "fiscal_adjustment_required",
    descending: bool = True
) -> list:

    allowed_metrics = {
        "initial_debt_to_gdp",
        "final_debt_to_gdp",
        "debt_change",
        "relative_debt_change",
        "interest_growth_differential",
        "fiscal_adjustment_required",
        "years_to_threshold"
    }

    if metric not in allowed_metrics:

        raise ValueError(
            "Unsupported ranking metric"
        )

    results = [
        calculate_comparative_metrics(forecast)
        for forecast in forecasts.values()
    ]

    valid_results = [
        result
        for result in results
        if result[metric] is not None
    ]

    missing_results = [
        result
        for result in results
        if result[metric] is None
    ]

    ranked = sorted(
        valid_results,
        key=lambda result: result[metric],
        reverse=descending
    )

    for position, result in enumerate(
        ranked,
        start=1
    ):

        result["rank"] = position

    for result in missing_results:

        result["rank"] = None

    return ranked + missing_results