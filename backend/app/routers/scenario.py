from fastapi import APIRouter, HTTPException
from typing import Dict

from app.schemas.scenario import (
    ScenarioComparisonRequest,
    ScenarioResult,
    PolicyComparisonRequest,
    PolicyComparisonResponse
)

from app.algorithms.scenario_analysis import compare_scenarios
from app.algorithms.policy_analysis import compare_policy


router = APIRouter(
    prefix="/scenarios",
    tags=["Scenario Analysis"]
)


@router.post(
    "/compare",
    response_model=Dict[str, ScenarioResult]
)
def create_scenario_comparison(
    request: ScenarioComparisonRequest
):

    scenarios = {
        name: assumptions.model_dump()
        for name, assumptions in request.scenarios.items()
    }

    return compare_scenarios(
        initial_debt=request.initial_debt,
        start_year=request.start_year,
        years=request.years,
        scenarios=scenarios,
        stress_threshold=request.stress_threshold
    )


@router.post(
    "/policy",
    response_model=PolicyComparisonResponse
)
def create_policy_comparison(
    request: PolicyComparisonRequest
):

    try:
        return compare_policy(
            **request.model_dump()
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )