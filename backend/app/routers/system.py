from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.config import settings

from app.services.world_bank import (
    get_cache_stats
)

from app.services.health import (
    check_liveness,
    check_readiness,
    get_application_diagnostics
)


router = APIRouter(
    prefix="/system",
    tags=["System Monitoring"]
)


@router.get("/cache")
def retrieve_cache_statistics():

    return {
        "cache": "world_bank",
        "statistics": get_cache_stats()
    }


@router.get("/live")
def retrieve_liveness():

    return check_liveness()


@router.get("/ready")
def retrieve_readiness():

    result = check_readiness()

    if result["status"] != "ready":

        return JSONResponse(
            status_code=503,
            content=result
        )

    return result


@router.get("/diagnostics")
def retrieve_diagnostics():

    if settings.environment == "production":

        return JSONResponse(
            status_code=404,
            content={"detail": "Not found"}
        )

    return get_application_diagnostics()