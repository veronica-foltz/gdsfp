from fastapi import FastAPI

app = FastAPI(
    title="GDS&FP",
    description="Global Debt Sustainability & Forecasting Platform",
    version="0.1.0"
)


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