def calculate_interest_payments(
    total_debt: float,
    interest_rate: float
) -> float:

    if total_debt < 0:
        raise ValueError("Debt cannot be negative")

    if interest_rate < 0:
        raise ValueError("Interest rate cannot be negative")

    return total_debt * interest_rate


def calculate_interest_burden(
    total_debt: float,
    interest_rate: float,
    government_revenue: float
) -> float:

    if government_revenue <= 0:
        raise ValueError("Revenue must be positive")

    interest_payments = calculate_interest_payments(
        total_debt,
        interest_rate
    )

    return interest_payments / government_revenue