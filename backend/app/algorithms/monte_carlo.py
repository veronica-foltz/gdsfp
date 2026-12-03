import numpy as np

from typing import Optional

from app.algorithms.correlation import (
    build_covariance_matrix
)


def simulate_debt(
    initial_debt: float,
    interest_rate_mean: float,
    interest_rate_std: float,
    gdp_growth_mean: float,
    gdp_growth_std: float,
    primary_balance_mean: float,
    primary_balance_std: float,
    years: int,
    simulations: int = 10000,
    seed: Optional[int] = None,
    correlation_matrix: Optional[list] = None
) -> np.ndarray:

    if not np.isfinite(initial_debt) or initial_debt < 0:
        raise ValueError("Initial debt must be finite and non-negative")

    if years < 1 or simulations < 1:
        raise ValueError("Years and simulations must be positive")

    means = [
        interest_rate_mean,
        gdp_growth_mean,
        primary_balance_mean
    ]

    std_devs = [
        interest_rate_std,
        gdp_growth_std,
        primary_balance_std
    ]

    if not np.all(np.isfinite(means)):
        raise ValueError("Means must be finite")

    if not np.all(np.isfinite(std_devs)):
        raise ValueError("Standard deviations must be finite")

    if any(std < 0 for std in std_devs):
        raise ValueError("Standard deviations cannot be negative")

    if interest_rate_mean < 0 or gdp_growth_mean <= -1:
        raise ValueError("Invalid economic assumptions")

    covariance = None

    if correlation_matrix is not None:

        covariance = build_covariance_matrix(
            std_devs,
            correlation_matrix
        )

    rng = np.random.default_rng(seed)

    debt_paths = np.zeros(
        (simulations, years + 1)
    )

    debt_paths[:, 0] = initial_debt

    for year in range(1, years + 1):

        if covariance is not None:

            samples = rng.multivariate_normal(
                mean=means,
                cov=covariance,
                size=simulations,
                check_valid="raise",
                method="eigh"
            )
            interest_rates = samples[:, 0]
            growth_rates = samples[:, 1]
            primary_balances = samples[:, 2]

        else:

            interest_rates = rng.normal(
                interest_rate_mean,
                interest_rate_std,
                simulations
            )

            growth_rates = rng.normal(
                gdp_growth_mean,
                gdp_growth_std,
                simulations
            )

            primary_balances = rng.normal(
                primary_balance_mean,
                primary_balance_std,
                simulations
            )

        interest_rates = np.maximum(
            interest_rates, 0
        )

        growth_rates = np.maximum(
            growth_rates, -0.99
        )

        debt_paths[:, year] = (
            (1 + interest_rates)
            / (1 + growth_rates)
            * debt_paths[:, year - 1]
            - primary_balances
        )

    return debt_paths