from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.security import hash_session_token


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_patient(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> dict:
    """Resolve patient identity from the server-side session only.

    The frontend/Agentforce must never supply patient_id. If an older demo
    portal user has no patients row yet, create it from that user's own
    verified portal profile.
    """
    if not credentials or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token.")

    token = credentials.credentials.strip()
    user = db.execute(
        text(
            """
            SELECT u.user_id, u.customer_id, u.first_name, u.last_name,
                   u.email, u.phone, u.role, u.status
            FROM sessions s
            JOIN portal_users u ON u.user_id = s.user_id
            WHERE s.refresh_token_hash = :token_hash
              AND s.revoked_at IS NULL
              AND s.expires_at > now()
              AND u.status = 'ACTIVE'
            LIMIT 1
            """
        ),
        {"token_hash": hash_session_token(token)},
    ).mappings().first()

    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired session.")

    patient = db.execute(
        text("SELECT patient_id FROM patients WHERE user_id = :user_id LIMIT 1"),
        {"user_id": user["user_id"]},
    ).mappings().first()

    if not patient:
        patient = db.execute(
            text(
                """
                INSERT INTO patients (
                    user_id, customer_id, first_name, last_name, phone, email, status
                ) VALUES (
                    :user_id, :customer_id, :first_name, :last_name, :phone, :email, 'ACTIVE'
                )
                RETURNING patient_id
                """
            ),
            dict(user),
        ).mappings().first()
        db.commit()

    return {**dict(user), "patient_id": patient["patient_id"]}
