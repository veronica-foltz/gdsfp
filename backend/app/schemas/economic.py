from pydantic import BaseModel
from typing import List


class EconomicRecord(BaseModel):
    year: int
    value: float


class EconomicDataResponse(BaseModel):
    country_code: str
    indicator: str
    source: str
    records: List[EconomicRecord]