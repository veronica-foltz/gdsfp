from fastapi import FastAPI
from app.routers import forecast
from app.routers import fiscal
from app.routers import economic

app = FastAPI(
    title="GDS&FP",
    description="Global Debt Sustainability & Forecasting Platform",
    version="0.1.0"
)

app.include_router(forecast.router)
app.include_router(fiscal.router)
app.include_router(economic.router)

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