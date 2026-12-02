from fastapi import APIRouter

from app.schemas.fiscal import (
    FiscalAnalysisRequest,
    FiscalAnalysisResponse
)

from app.algorithms.debt_dynamics import (
    calculate_next_year_debt
)

from app.algorithms.debt_servicing import (
    calculate_interest_payments,
    calculate_interest_burden
)

from app.algorithms.debt_stabilization import (
    calculate_stabilizing_balance
)


router = APIRouter(
    prefix="/fiscal",
    tags=["Fiscal Sustainability"]
)


@router.post("/analyze", response_model=FiscalAnalysisResponse)
def analyze_fiscal(request: FiscalAnalysisRequest):

    debt_to_gdp = request.total_debt / request.gdp

    interest_payments = calculate_interest_payments(
        request.total_debt,
        request.interest_rate
    )

    interest_burden = calculate_interest_burden(
        request.total_debt,
        request.interest_rate,
        request.government_revenue
    )

    stabilizing_balance = calculate_stabilizing_balance(
        debt_to_gdp,
        request.interest_rate,
        request.gdp_growth
    )

    fiscal_adjustment = max(
        0,
        stabilizing_balance - request.primary_balance
    )

    next_year_debt = calculate_next_year_debt(
        debt_to_gdp,
        request.interest_rate,
        request.gdp_growth,
        request.primary_balance
    )

    return {
        "debt_to_gdp": debt_to_gdp,
        "interest_payments": interest_payments,
        "interest_burden": interest_burden,
        "stabilizing_balance": stabilizing_balance,
        "fiscal_adjustment_required": fiscal_adjustment,
        "projected_next_year_debt_to_gdp": next_year_debt
    }