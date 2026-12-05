from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, List, Optional, Literal

from app.schemas.scenario import ScenarioResult


class CountryAssumptions(BaseModel):

    model_config = ConfigDict(allow_inf_nan=False)

    interest_rate: float = Field(ge=0)
    primary_balance: float


class CountryComparisonRequest(BaseModel):

    model_config = ConfigDict(allow_inf_nan=False)

    countries: Dict[str, CountryAssumptions] = Field(
        min_length=1,
        max_length=10
    )

    years: int = Field(default=30, ge=1, le=100)

    stress_threshold: float = Field(default=2.0, gt=0)

    ranking_metric: Literal[
        "initial_debt_to_gdp",
        "final_debt_to_gdp",
        "debt_change",
        "relative_debt_change",
        "interest_growth_differential",
        "fiscal_adjustment_required",
        "years_to_threshold"
    ] = "fiscal_adjustment_required"

    descending: bool = True


class CountryForecastResult(ScenarioResult):

    country_code: str
    start_year: int
    initial_debt_to_gdp: float
    nominal_gdp_growth: float
    interest_rate: float
    primary_balance: float


class CountryRanking(BaseModel):

    rank: Optional[int] = None
    country_code: str
    start_year: int

    initial_debt_to_gdp: float
    final_debt_to_gdp: float

    debt_change: float
    relative_debt_change: Optional[float] = None

    interest_growth_differential: float
    stabilizing_balance: float
    fiscal_adjustment_required: float

    debt_direction: str

    threshold_year: Optional[int] = None
    years_to_threshold: Optional[int] = None


class CountryComparisonResponse(BaseModel):

    requested_countries: int
    successful_countries: int
    failed_countries: int

    ranking_metric: str
    descending: bool

    forecasts: Dict[str, CountryForecastResult]

    rankings: List[CountryRanking]

    errors: Dict[str, str]