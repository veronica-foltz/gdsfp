from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, List, Optional

from app.schemas.forecast import DebtProjection


class ScenarioAssumptions(BaseModel):

    model_config = ConfigDict(allow_inf_nan=False)

    interest_rate: float = Field(ge=0)
    gdp_growth: float = Field(gt=-1)
    primary_balance: float


class ScenarioComparisonRequest(BaseModel):

    model_config = ConfigDict(allow_inf_nan=False)

    initial_debt: float = Field(ge=0)
    start_year: int = Field(ge=1900, le=2100)
    years: int = Field(ge=1, le=100)
    stress_threshold: float = Field(default=2.0, gt=0)
    scenarios: Dict[str, ScenarioAssumptions] = Field(
        min_length=1,
        max_length=20
    )


class ScenarioResult(BaseModel):

    projections: List[DebtProjection]
    final_debt_to_gdp: float
    threshold_year: Optional[int] = None
    stabilizing_balance: float
    fiscal_adjustment_required: float


class PolicyComparisonRequest(ScenarioAssumptions):

    initial_debt: float = Field(ge=0)
    start_year: int = Field(ge=1900, le=2100)
    years: int = Field(ge=1, le=100)
    stress_threshold: float = Field(default=2.0, gt=0)

    interest_rate_change: float = 0
    gdp_growth_change: float = 0
    primary_balance_change: float = 0


class PolicyComparisonResponse(BaseModel):

    baseline: ScenarioResult
    policy: ScenarioResult
    debt_reduction: float