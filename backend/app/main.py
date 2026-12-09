from fastapi import FastAPI
from app.routers import forecast
from app.routers import fiscal
from app.routers import economic
from app.routers import country_profile
from app.routers import scenario
from app.routers import quantitative
from app.routers import historical
from app.routers import comparison
from app.routers import backtesting
from app.routers import system
import logging
from app.core.config import settings
from fastapi.middleware.cors import CORSMiddleware
from app.core.security import (
    SecurityHeadersMiddleware,
    RequestSizeMiddleware
)
from app.routers import data_sources

logging.basicConfig(
    level=settings.log_level,
    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(name)s | "
        "%(message)s"
    )
)

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug
)

app.add_middleware(
    RequestSizeMiddleware
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
    max_age=600
)

app.add_middleware(
    SecurityHeadersMiddleware
)

app.include_router(forecast.router)
app.include_router(fiscal.router)
app.include_router(economic.router)
app.include_router(country_profile.router)
app.include_router(scenario.router)
app.include_router(quantitative.router)
app.include_router(historical.router)
app.include_router(comparison.router)
app.include_router(backtesting.router)
app.include_router(system.router)
app.include_router(data_sources.router)

@app.get("/")
def root():
    return {
        "application": "GDS&FP",
        "status": "running",
        "version": "0.1.0"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}