import httpx

from fastapi import APIRouter, HTTPException

from app.schemas.backtesting import (
    BacktestRequest,
    BacktestResponse
)

from app.services.historical_data import (
    get_historical_data
)

from app.algorithms.historical_preprocessing import (
    prepare_historical_data
)

from app.algorithms.backtest_calibration import (
    calibrate_backtest_assumptions
)

from app.algorithms.backtesting import (
    backtest_debt_forecast
)

from app.algorithms.model_evaluation import (
    evaluate_model_performance
)


router = APIRouter(
    prefix="/backtesting",
    tags=["Model Validation"]
)


@router.post(
    "/{country_code}",
    response_model=BacktestResponse
)
def backtest_country(
    country_code: str,
    request: BacktestRequest
):

    try:

        country_code = country_code.strip().upper()

        if request.start_year >= request.end_year:

            raise ValueError(
                "End year must exceed start year"
            )

        if (
            request.calibration_start_year
            >= request.start_year
        ):
            raise ValueError(
                "Calibration must begin before the forecast"
            )

        historical_data = get_historical_data(
            country_code=country_code,
            start_year=request.calibration_start_year,
            end_year=request.end_year
        )

        historical_df = prepare_historical_data(
            historical_data
        )

        calibration = calibrate_backtest_assumptions(
            historical_df=historical_df,
            forecast_start_year=request.start_year,
            min_observations=request.min_observations
        )

        gdp_growth = calibration[
            "parameters"
        ]["nominal_gdp_growth"]["mean"]

        historical_debt = [
            {
                "year": record["year"],
                "debt_to_gdp": record["value"] / 100
            }
            for record in historical_data["debt_to_gdp"]
        ]

        backtest = backtest_debt_forecast(
            historical_debt=historical_debt,
            interest_rate=request.interest_rate,
            gdp_growth=gdp_growth,
            primary_balance=request.primary_balance,
            start_year=request.start_year,
            end_year=request.end_year
        )

        performance = evaluate_model_performance(
            backtest
        )

        return {
            "country_code": country_code,
            "source": "World Bank",
            "calibration": {
                "country_code": country_code,
                "source": "World Bank",
                **calibration
            },
            "backtest": backtest,
            "performance": performance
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