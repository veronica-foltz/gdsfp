from pydantic import BaseModel, Field
from typing import List


class ForecastRequest(BaseModel):
    initial_debt: float = Field(ge=0)
    interest_rate: float = Field(ge=0)
    gdp_growth: float = Field(gt=-1)
    primary_balance: float
    start_year: int = Field(ge=1900, le=2100)
    years: int = Field(ge=1, le=100)


class DebtProjection(BaseModel):
    year: int
    debt_to_gdp: float


class ForecastResponse(BaseModel):
    projections: List[DebtProjection]