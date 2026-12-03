import numpy as np


def calculate_risk_metrics(
    debt_paths: np.ndarray,
    start_year: int,
    stress_threshold: float = 2.0
) -> dict:

    if debt_paths.ndim != 2:
        raise ValueError("Debt paths must be a 2D array")

    if debt_paths.shape[0] == 0 or debt_paths.shape[1] < 2:
        raise ValueError("Debt paths cannot be empty")

    if not np.all(np.isfinite(debt_paths)):
        raise ValueError("Debt paths must contain finite values")

    if not np.isfinite(stress_threshold) or stress_threshold <= 0:
        raise ValueError("Stress threshold must be finite and positive")

    final_debt = debt_paths[:, -1]

    final_threshold_probability = np.mean(
        final_debt >= stress_threshold
    )

    crossing_probability = np.mean(
        np.any(
            debt_paths >= stress_threshold,
            axis=1
        )
    )

    annual_projections = []

    for year in range(debt_paths.shape[1]):

        annual_debt = debt_paths[:, year]

        annual_projections.append({
            "year": start_year + year,
            "mean": float(np.mean(annual_debt)),
            "median": float(np.median(annual_debt)),
            "p5": float(np.percentile(annual_debt, 5)),
            "p95": float(np.percentile(annual_debt, 95)),
            "threshold_probability": float(
                np.mean(annual_debt >= stress_threshold)
            )
        })

    return {
        "simulations": debt_paths.shape[0],
        "final_mean": float(np.mean(final_debt)),
        "final_median": float(np.median(final_debt)),
        "final_std": float(np.std(final_debt)),
        "final_p5": float(np.percentile(final_debt, 5)),
        "final_p95": float(np.percentile(final_debt, 95)),
        "final_threshold_probability": float(
            final_threshold_probability
        ),
        "crossing_probability": float(
            crossing_probability
        ),
        "annual_projections": annual_projections
    }