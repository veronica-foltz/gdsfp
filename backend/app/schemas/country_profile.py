from pydantic import BaseModel
from typing import Optional
from pydantic import Field, ConfigDict
from typing import List
from app.schemas.forecast import DebtProjection


class CountryProfileResponse(BaseModel):

    country_code: str
    year: int
    gdp: float
    real_gdp_growth: float
    gdp_deflator: float
    nominal_gdp_growth: float
    debt_to_gdp: float
    revenue_to_gdp: float
    population: Optional[float] = None
    source: str

class CountryForecastRequest(BaseModel):

    model_config = ConfigDict(allow_inf_nan=False)

    interest_rate: float = Field(ge=0)
    primary_balance: float
    years: int = Field(ge=1, le=100)
    stress_threshold: float = Field(default=2.0, gt=0)


class CountryForecastResponse(BaseModel):

    profile: CountryProfileResponse
    assumptions: CountryForecastRequest
    projections: List[DebtProjection]
    threshold_year: Optional[int] = None
    stabilizing_balance: float
    fiscal_adjustment_required: float