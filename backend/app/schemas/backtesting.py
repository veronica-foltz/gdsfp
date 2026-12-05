from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional

from app.schemas.historical import (
    HistoricalCalibrationResponse
)


class BacktestRequest(BaseModel):

    model_config = ConfigDict(allow_inf_nan=False)

    calibration_start_year: int = Field(
        default=2000,
        ge=1960,
        le=2100
    )

    start_year: int = Field(ge=1960, le=2100)

    end_year: int = Field(ge=1960, le=2100)

    interest_rate: float = Field(ge=0)

    primary_balance: float

    min_observations: int = Field(
        default=10,
        ge=2
    )


class ForecastErrorMetrics(BaseModel):

    observations: int
    mae: float
    mse: float
    rmse: float
    mape: Optional[float] = None
    bias: float
    maximum_absolute_error: float


class HistoricalComparison(BaseModel):

    year: int
    actual: float
    predicted: float
    error: float
    absolute_error: float


class BacktestAssumptions(BaseModel):

    interest_rate: float
    gdp_growth: float
    primary_balance: float


class BacktestResult(BaseModel):

    start_year: int
    end_year: int
    initial_debt_to_gdp: float
    evaluated_years: int
    missing_years: int

    assumptions: BacktestAssumptions

    metrics: ForecastErrorMetrics

    comparisons: List[HistoricalComparison]


class ModelPerformance(BaseModel):

    model_metrics: ForecastErrorMetrics

    benchmark_metrics: ForecastErrorMetrics

    skill_score: Optional[float] = None

    rmse_improvement: float

    outperforms_benchmark: bool

    benchmark_type: str


class BacktestResponse(BaseModel):

    country_code: str

    source: str

    calibration: HistoricalCalibrationResponse

    backtest: BacktestResult

    performance: ModelPerformance