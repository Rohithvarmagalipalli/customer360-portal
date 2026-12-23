from fastapi import FastAPI, HTTPException

from app.database import check_database_connection
from app.routes.auth import router as auth_router

app = FastAPI(
    title="Customer360 Portal API",
    description="Backend API for customer registration, OTP login, profile updates, Salesforce sync, ETL, and Agentforce integration.",
    version="0.1.0",
)

app.include_router(auth_router)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Return a simple health status for local development checks."""
    return {
        "status": "ok",
        "service": "customer360-portal-api",
    }


@app.get("/health/db")
def database_health_check() -> dict[str, str]:
    """Check whether the backend can connect to PostgreSQL."""
    try:
        connected = check_database_connection()
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed. Check Docker PostgreSQL and DATABASE_URL in .env.",
        ) from exc

    if not connected:
        raise HTTPException(
            status_code=503,
            detail="Database check returned an unexpected result.",
        )

    return {
        "status": "ok",
        "database": "connected",
    }
