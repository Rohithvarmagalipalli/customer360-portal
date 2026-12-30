from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.database import check_database_connection
from app.routes.auth import router as auth_router
from app.routes.care import router as care_router

app = FastAPI(
    title="Care360 Portal API",
    description="Backend API for patient registration, OTP login, appointments, insurance, billing, Salesforce sync, ETL, and Agentforce integration.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(care_router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "care360-portal-api"}


@app.get("/health/db")
def database_health_check() -> dict[str, str]:
    try:
        connected = check_database_connection()
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed. Check Docker PostgreSQL and DATABASE_URL in .env.",
        ) from exc

    if not connected:
        raise HTTPException(status_code=503, detail="Database check returned an unexpected result.")

    return {"status": "ok", "database": "connected"}
