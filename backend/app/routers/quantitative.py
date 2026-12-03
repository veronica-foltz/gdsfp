from fastapi import APIRouter, HTTPException

from app.schemas.quantitative import (
    MonteCarloRequest,
    MonteCarloResponse
)

from app.algorithms.monte_carlo import simulate_debt

from app.algorithms.risk_metrics import (
    calculate_risk_metrics
)

from app.schemas.quantitative import (
    SensitivityRequest,
    SensitivityResponse
)

from app.algorithms.sensitivity_analysis import (
    calculate_sensitivity
)


router = APIRouter(
    prefix="/quantitative",
    tags=["Quantitative Risk Analysis"]
)


@router.post(
    "/monte-carlo",
    response_model=MonteCarloResponse
)
def create_monte_carlo_simulation(
    request: MonteCarloRequest
):

    try:

        assumptions = request.model_dump(
            exclude={
                "start_year",
                "stress_threshold"
            }
        )

        debt_paths = simulate_debt(
            **assumptions
        )

        return calculate_risk_metrics(
            debt_paths=debt_paths,
            start_year=request.start_year,
            stress_threshold=request.stress_threshold
        )

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

@router.post(
    "/sensitivity",
    response_model=SensitivityResponse
)
def create_sensitivity_analysis(
    request: SensitivityRequest
):

    try:

        results = calculate_sensitivity(
            **request.model_dump()
        )

        return {
            "results": results
        }

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )