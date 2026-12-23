import os
from pathlib import Path

from dotenv import load_dotenv

# backend/app/config.py -> project root is three levels up:
# app -> backend -> customer360-portal
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def get_database_url() -> str:
    """Return the SQLAlchemy database URL from the local .env file.

    The .env file stores a normal PostgreSQL URL such as:
    postgresql://customer360_app:password@localhost:5432/customer360

    SQLAlchemy needs the psycopg driver name in the URL, so we convert it to:
    postgresql+psycopg://customer360_app:password@localhost:5432/customer360
    """
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError(
            "DATABASE_URL is missing. Check the .env file in the project root."
        )

    if database_url.startswith("postgresql://"):
        return database_url.replace("postgresql://", "postgresql+psycopg://", 1)

    return database_url
