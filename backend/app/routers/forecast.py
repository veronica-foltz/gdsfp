from fastapi import APIRouter

from app.schemas.forecast import (
    ForecastRequest,
    ForecastResponse
)

from app.algorithms.debt_dynamics import forecast_debt


router = APIRouter(
    prefix="/forecast",
    tags=["Forecasting"]
)


@router.post("/", response_model=ForecastResponse)
def create_forecast(request: ForecastRequest):

    projections = forecast_debt(
        initial_debt=request.initial_debt,
        interest_rate=request.interest_rate,
        gdp_growth=request.gdp_growth,
        primary_balance=request.primary_balance,
        start_year=request.start_year,
        years=request.years
    )

    return {"projections": projections}