from pydantic import BaseModel, Field, ConfigDict


class FiscalAnalysisRequest(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)

    total_debt: float = Field(ge=0)
    gdp: float = Field(gt=0)
    government_revenue: float = Field(gt=0)
    interest_rate: float = Field(ge=0)
    gdp_growth: float = Field(gt=-1)
    primary_balance: float


class FiscalAnalysisResponse(BaseModel):
    debt_to_gdp: float
    interest_payments: float
    interest_burden: float
    stabilizing_balance: float
    fiscal_adjustment_required: float
    projected_next_year_debt_to_gdp: float