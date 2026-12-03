import numpy as np

from typing import Optional


def sample_economic_variable(
    mean: float,
    std_dev: float,
    size: int,
    seed: Optional[int] = None
) -> np.ndarray:

    if not np.isfinite(mean):
        raise ValueError("Mean must be finite")

    if not np.isfinite(std_dev) or std_dev < 0:
        raise ValueError(
            "Standard deviation must be finite and non-negative"
        )

    if size < 1:
        raise ValueError("Sample size must be positive")

    rng = np.random.default_rng(seed)

    samples = rng.normal(
        loc=mean,
        scale=std_dev,
        size=size
    )

    return samples