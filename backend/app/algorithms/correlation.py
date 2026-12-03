import numpy as np


def build_covariance_matrix(
    standard_deviations: list,
    correlation_matrix: list
) -> np.ndarray:

    std_devs = np.asarray(
        standard_deviations,
        dtype=float
    )

    correlations = np.asarray(
        correlation_matrix,
        dtype=float
    )

    if std_devs.ndim != 1 or std_devs.size == 0:
        raise ValueError(
            "Standard deviations must be a non-empty 1D array"
        )

    if not np.all(np.isfinite(std_devs)):
        raise ValueError(
            "Standard deviations must be finite"
        )

    if np.any(std_devs < 0):
        raise ValueError(
            "Standard deviations cannot be negative"
        )

    n = len(std_devs)

    if correlations.shape != (n, n):
        raise ValueError(
            "Invalid correlation matrix dimensions"
        )

    if not np.all(np.isfinite(correlations)):
        raise ValueError(
            "Correlations must be finite"
        )

    if np.any(np.abs(correlations) > 1):
        raise ValueError(
            "Correlations must be between -1 and 1"
        )

    if not np.allclose(
        correlations,
        correlations.T
    ):
        raise ValueError(
            "Correlation matrix must be symmetric"
        )

    if not np.allclose(
        np.diag(correlations), 1
    ):
        raise ValueError(
            "Diagonal values must equal 1"
        )

    eigenvalues = np.linalg.eigvalsh(
        correlations
    )

    if np.any(eigenvalues < -1e-10):
        raise ValueError(
            "Correlation matrix must be positive semidefinite"
        )

    covariance_matrix = (
        np.outer(std_devs, std_devs)
        * correlations
    )

    return covariance_matrix