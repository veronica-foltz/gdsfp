import httpx

from fastapi import APIRouter, HTTPException

from app.services.country_profile import build_country_profile
from app.schemas.country_profile import CountryProfileResponse

from app.schemas.country_profile import (
    CountryForecastRequest,
    CountryForecastResponse
)

from app.algorithms.debt_dynamics import forecast_debt

from app.algorithms.fiscal_stress import find_threshold_year

from app.algorithms.debt_stabilization import (
    calculate_stabilizing_balance
)


router = APIRouter(
    prefix="/countries",
    tags=["Country Profiles"]
)


@router.get(
    "/{country_code}/profile",
    response_model=CountryProfileResponse
)
def retrieve_country_profile(country_code: str):

    try:
        return build_country_profile(country_code)

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="World Bank API timed out"
        )

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="World Bank API request failed"
        )

@router.post(
    "/{country_code}/forecast",
    response_model=CountryForecastResponse
)
def create_country_forecast(
    country_code: str,
    request: CountryForecastRequest
):

    profile = retrieve_country_profile(country_code)

    projections = forecast_debt(
        initial_debt=profile["debt_to_gdp"],
        interest_rate=request.interest_rate,
        gdp_growth=profile["nominal_gdp_growth"],
        primary_balance=request.primary_balance,
        start_year=profile["year"],
        years=request.years
    )

    threshold_year = find_threshold_year(
        projections,
        request.stress_threshold
    )

    stabilizing_balance = calculate_stabilizing_balance(
        profile["debt_to_gdp"],
        request.interest_rate,
        profile["nominal_gdp_growth"]
    )

    fiscal_adjustment = max(
        0,
        stabilizing_balance - request.primary_balance
    )

    return {
        "profile": profile,
        "assumptions": request,
        "projections": projections,
        "threshold_year": threshold_year,
        "stabilizing_balance": stabilizing_balance,
        "fiscal_adjustment_required": fiscal_adjustment
    }