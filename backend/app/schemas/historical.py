from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, List, Optional

from app.schemas.quantitative import MonteCarloResponse


class HistoricalCalibrationRequest(BaseModel):

    start_year: int = Field(default=2000, ge=1960, le=2100)
    end_year: int = Field(default=2024, ge=1960, le=2100)

    min_observations: int = Field(default=10, ge=2)


class EconomicParameters(BaseModel):

    mean: float
    std: float


class HistoricalCalibrationResponse(BaseModel):

    country_code: str
    source: str
    observations: int
    start_year: int
    end_year: int

    variables: List[str]

    parameters: Dict[str, EconomicParameters]

    correlation_matrix: Optional[List[List[float]]] = None

    covariance_matrix: List[List[float]]


class HistoricalSimulationRequest(HistoricalCalibrationRequest):

    model_config = ConfigDict(allow_inf_nan=False)

    initial_debt: float = Field(ge=0)

    interest_rate_mean: float = Field(ge=0, le=1)
    interest_rate_std: float = Field(ge=0, le=1)

    primary_balance_mean: float = Field(ge=-1, le=1)
    primary_balance_std: float = Field(ge=0, le=1)

    forecast_start_year: int = Field(ge=1900, le=2100)

    years: int = Field(ge=1, le=100)

    simulations: int = Field(
        default=10000,
        ge=1,
        le=50000
    )

    stress_threshold: float = Field(default=2.0, gt=0)

    seed: Optional[int] = Field(default=None, ge=0)


class HistoricalSimulationResponse(BaseModel):

    calibration: HistoricalCalibrationResponse

    risk: MonteCarloResponse