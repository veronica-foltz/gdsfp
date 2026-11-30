from typing import Optional


def find_threshold_year(
    projections: list,
    threshold: float
) -> Optional[int]:
    """
    Return the first year projected debt-to-GDP
    reaches or exceeds the specified threshold.

    Return None if the threshold is never reached.
    """

    if threshold <= 0:
        raise ValueError("Threshold must be positive")

    for projection in projections:
        if projection["debt_to_gdp"] >= threshold:
            return projection["year"]

    return None