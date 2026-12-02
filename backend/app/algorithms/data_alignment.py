from typing import Optional


def find_latest_common_year(
    indicators: dict
) -> Optional[int]:

    if not indicators:
        return None

    year_sets = []

    for records in indicators.values():

        years = {
            record["year"]
            for record in records
        }

        year_sets.append(years)

    common_years = set.intersection(*year_sets)

    if not common_years:
        return None

    return max(common_years)

def align_indicators_by_year(
    indicators: dict,
    year: int
) -> dict:

    aligned = {}

    for name, records in indicators.items():

        year_map = {
            record["year"]: record["value"]
            for record in records
        }

        aligned[name] = year_map.get(year)

    return aligned