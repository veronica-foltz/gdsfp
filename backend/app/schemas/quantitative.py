from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from typing import Dict


class MonteCarloRequest(BaseModel):

    model_config = ConfigDict(allow_inf_nan=False)

    initial_debt: float = Field(ge=0)

    interest_rate_mean: float = Field(ge=0, le=1)
    interest_rate_std: float = Field(ge=0, le=1)

    gdp_growth_mean: float = Field(ge=-0.99, le=1)
    gdp_growth_std: float = Field(ge=0, le=1)

    primary_balance_mean: float = Field(ge=-1, le=1)
    primary_balance_std: float = Field(ge=0, le=1)

    start_year: int = Field(ge=1900, le=2100)
    years: int = Field(ge=1, le=100)

    simulations: int = Field(
        default=10000,
        ge=1,
        le=50000
    )

    stress_threshold: float = Field(default=2.0, gt=0)

    seed: Optional[int] = Field(default=None, ge=0)

    correlation_matrix: Optional[List[List[float]]] = None


class AnnualRiskProjection(BaseModel):

    year: int
    mean: float
    median: float
    p5: float
    p95: float
    threshold_probability: float


class MonteCarloResponse(BaseModel):

    simulations: int
    final_mean: float
    final_median: float
    final_std: float
    final_p5: float
    final_p95: float
    final_threshold_probability: float
    crossing_probability: float

    annual_projections: List[AnnualRiskProjection]

class SensitivityRequest(BaseModel):

    model_config = ConfigDict(allow_inf_nan=False)

    initial_debt: float = Field(ge=0)
    interest_rate: float = Field(ge=0)
    gdp_growth: float = Field(gt=-1)
    primary_balance: float

    start_year: int = Field(ge=1900, le=2100)
    years: int = Field(ge=1, le=100)

    change: float = Field(
        default=0.01,
        gt=0,
        le=1
    )


class SensitivityResult(BaseModel):

    baseline: float
    adjusted: float
    difference: float
    sensitivity: float


class SensitivityResponse(BaseModel):

    results: Dict[str, SensitivityResult]