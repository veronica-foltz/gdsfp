from fastapi import APIRouter

from app.services.world_bank import (
    get_cache_stats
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