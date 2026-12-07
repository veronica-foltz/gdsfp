import httpx

from fastapi import APIRouter, HTTPException

from app.services.world_bank import get_indicator
from app.schemas.economic import EconomicDataResponse


router = APIRouter(
    prefix="/economic",
    tags=["Economic Data"]
)


INDICATORS = {
    "gdp": "NY.GDP.MKTP.CD",
    "gdp_growth": "NY.GDP.MKTP.KD.ZG",
    "gdp_deflator": "NY.GDP.DEFL.KD.ZG",
    "debt": "GC.DOD.TOTL.GD.ZS",
    "revenue": "GC.REV.XGRT.GD.ZS",
    "population": "SP.POP.TOTL"
}


@router.get(
    "/{country_code}/{indicator}",
    response_model=EconomicDataResponse
)
def retrieve_economic_data(
    country_code: str,
    indicator: str

):

    if indicator not in INDICATORS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported economic indicator"
        )

    country_code = country_code.upper()

    try:
        records = get_indicator(
            country_code,
            INDICATORS[indicator]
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
    
    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    if not records:
        raise HTTPException(
            status_code=404,
            detail="No economic data available"
        )

    return {
        "country_code": country_code,
        "indicator": indicator,
        "source": "World Bank",
        "records": records
    }