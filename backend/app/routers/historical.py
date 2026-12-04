import httpx

from fastapi import APIRouter, HTTPException

from app.services.historical_data import (
    get_historical_data
)

from app.algorithms.historical_preprocessing import (
    prepare_historical_data
)

from app.algorithms.historical_calibration import (
    estimate_parameters
)

from app.algorithms.monte_carlo import simulate_debt

from app.algorithms.risk_metrics import (
    calculate_risk_metrics
)

from app.schemas.historical import (
    HistoricalCalibrationRequest,
    HistoricalCalibrationResponse,
    HistoricalSimulationRequest,
    HistoricalSimulationResponse
)


router = APIRouter(
    prefix="/historical",
    tags=["Historical Calibration"]
)


@router.post(
    "/{country_code}/calibrate",
    response_model=HistoricalCalibrationResponse
)
def calibrate_country(
    country_code: str,
    request: HistoricalCalibrationRequest
):

    try:

        historical_data = get_historical_data(
            country_code,
            request.start_year,
            request.end_year
        )

        df = prepare_historical_data(
            historical_data
        )

        calibration = estimate_parameters(
            df,
            columns=["nominal_gdp_growth"],
            min_observations=request.min_observations
        )

        return {
            "country_code": country_code.upper(),
            "source": "World Bank",
            **calibration
        }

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
    "/{country_code}/simulate",
    response_model=HistoricalSimulationResponse
)
def simulate_calibrated_country(
    country_code: str,
    request: HistoricalSimulationRequest
):

    if request.end_year > request.forecast_start_year:

        raise HTTPException(
            status_code=422,
            detail="Calibration cannot use data after the forecast start year"
        )

    calibration = calibrate_country(
        country_code,
        request
    )

    growth = calibration["parameters"][
        "nominal_gdp_growth"
    ]

    try:

        debt_paths = simulate_debt(
            initial_debt=request.initial_debt,
            interest_rate_mean=request.interest_rate_mean,
            interest_rate_std=request.interest_rate_std,
            gdp_growth_mean=growth["mean"],
            gdp_growth_std=growth["std"],
            primary_balance_mean=request.primary_balance_mean,
            primary_balance_std=request.primary_balance_std,
            years=request.years,
            simulations=request.simulations,
            seed=request.seed
        )

        risk = calculate_risk_metrics(
            debt_paths=debt_paths,
            start_year=request.forecast_start_year,
            stress_threshold=request.stress_threshold
        )

        return {
            "calibration": calibration,
            "risk": risk
        }

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )