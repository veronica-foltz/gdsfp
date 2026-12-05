from fastapi import APIRouter, HTTPException

from app.services.country_comparison import (
    get_country_profiles
)

from app.algorithms.country_forecasting import (
    compare_country_forecasts
)

from app.algorithms.comparative_risk import (
    rank_countries
)

from app.schemas.comparison import (
    CountryComparisonRequest,
    CountryComparisonResponse
)


router = APIRouter(
    prefix="/comparison",
    tags=["Country Comparison"]
)


@router.post(
    "/countries",
    response_model=CountryComparisonResponse
)
def compare_countries(
    request: CountryComparisonRequest
):

    try:

        assumptions = {}

        for code, values in request.countries.items():

            normalized_code = code.strip().upper()

            if (
                len(normalized_code) != 3
                or not normalized_code.isalpha()
                or not normalized_code.isascii()
            ):
                raise ValueError(
                    "Country codes must contain three letters"
                )

            if normalized_code in assumptions:
                raise ValueError(
                    f"Duplicate country code: {normalized_code}"
                )

            assumptions[normalized_code] = (
                values.model_dump()
            )

        profiles = get_country_profiles(
            list(assumptions.keys())
        )

        errors = profiles["errors"].copy()

        forecasts = {}

        if profiles["profiles"]:

            results = compare_country_forecasts(
                profiles=profiles["profiles"],
                assumptions=assumptions,
                years=request.years,
                stress_threshold=request.stress_threshold
            )

            forecasts = results["forecasts"]

            errors.update(results["errors"])

        rankings = rank_countries(
            forecasts=forecasts,
            metric=request.ranking_metric,
            descending=request.descending
        )

        return {
            "requested_countries": len(assumptions),
            "successful_countries": len(forecasts),
            "failed_countries": len(errors),
            "ranking_metric": request.ranking_metric,
            "descending": request.descending,
            "forecasts": forecasts,
            "rankings": rankings,
            "errors": errors
        }

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )