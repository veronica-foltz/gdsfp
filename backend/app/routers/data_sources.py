import httpx

from fastapi import APIRouter, HTTPException

from app.services.imf import (
    get_imf_indicator,
    IMF_INDICATORS
)

from app.services.fred import (
    get_fred_indicator,
    FRED_INDICATORS
)


router = APIRouter(
    prefix="/data-sources",
    tags=["Economic Data Sources"]
)


@router.get("/")
def retrieve_data_sources():

    return {
        "sources": {
            "world_bank": {
                "coverage": "International",
                "frequency": "Annual"
            },
            "imf": {
                "coverage": "International",
                "frequency": "Annual",
                "indicators": list(IMF_INDICATORS)
            },
            "fred": {
                "coverage": "United States",
                "frequency": "Varies by indicator",
                "indicators": list(FRED_INDICATORS)
            }
        }
    }


@router.get("/imf/{country_code}/{indicator}")
def retrieve_imf_data(
    country_code: str,
    indicator: str
):

    try:

        records = get_imf_indicator(
            country_code,
            indicator
        )

        if not records:
            raise HTTPException(
                status_code=404,
                detail="No IMF observations available"
            )

        return {
            "source": "IMF",
            "country_code": country_code.upper(),
            "indicator": indicator,
            "frequency": "Annual",
            "includes_estimates_and_projections": True,
            "records": records
        }

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except httpx.TimeoutException:

        raise HTTPException(
            status_code=504,
            detail="IMF request timed out"
        )

    except httpx.HTTPError:

        raise HTTPException(
            status_code=502,
            detail="IMF data request failed"
        )


@router.get("/fred/{indicator}")
def retrieve_fred_data(indicator: str):

    try:

        records = get_fred_indicator(indicator)

        if not records:
            raise HTTPException(
                status_code=404,
                detail="No FRED observations available"
            )

        return {
            "source": "FRED",
            "country_code": "USA",
            "indicator": indicator,
            "series_id": FRED_INDICATORS[indicator],
            "records": records
        }

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except httpx.TimeoutException:

        raise HTTPException(
            status_code=504,
            detail="FRED request timed out"
        )

    except httpx.HTTPError:

        raise HTTPException(
            status_code=502,
            detail="FRED data request failed"
        )