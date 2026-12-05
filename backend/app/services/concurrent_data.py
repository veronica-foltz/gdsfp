from concurrent.futures import (
    ThreadPoolExecutor,
    as_completed
)

from app.services.world_bank import (
    get_indicator
)


def fetch_indicators_concurrently(
    country_code: str,
    indicators: dict,
    max_workers: int = 4
) -> dict:

    if not indicators:

        raise ValueError(
            "At least one indicator is required"
        )

    if max_workers < 1 or max_workers > 8:

        raise ValueError(
            "Worker count must be between 1 and 8"
        )

    country_code = country_code.strip().upper()

    results = {}

    worker_count = min(
        max_workers,
        len(indicators)
    )

    with ThreadPoolExecutor(
        max_workers=worker_count
    ) as executor:

        futures = {
            executor.submit(
                get_indicator,
                country_code,
                indicator
            ): name
            for name, indicator in indicators.items()
        }

        for future in as_completed(futures):

            name = futures[future]

            results[name] = future.result()

    return {
        name: results[name]
        for name in indicators
    }