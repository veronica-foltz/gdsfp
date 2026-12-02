import httpx

from fastapi import APIRouter, HTTPException

from app.services.country_profile import build_country_profile
from app.schemas.country_profile import CountryProfileResponse


router = APIRouter(
    prefix="/countries",
    tags=["Country Profiles"]
)


@router.get(
    "/{country_code}/profile",
    response_model=CountryProfileResponse
)
def retrieve_country_profile(country_code: str):

    try:
        return build_country_profile(country_code)

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="World Bank API timed out"
        )

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="World Bank API request failed"
        )