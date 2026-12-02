from pydantic import BaseModel
from typing import Optional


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