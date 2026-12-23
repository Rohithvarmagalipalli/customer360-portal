from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import RegisterRequest, RegisterResponse
from app.security import hash_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_customer(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
) -> RegisterResponse:
    """Create a customer company and its first portal user.

    The user starts as PENDING_VERIFICATION. Week 3 will add email OTP
    verification and OTP on every login.
    """
    existing_user = db.execute(
        text(
            """
            SELECT user_id
            FROM portal_users
            WHERE lower(email) = :email
            LIMIT 1
            """
        ),
        {"email": payload.email},
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    try:
        customer_id = db.execute(
            text(
                """
                INSERT INTO customers (
                    company_name,
                    contact_email,
                    phone,
                    status
                )
                VALUES (
                    :company_name,
                    :contact_email,
                    :phone,
                    'PENDING'
                )
                RETURNING customer_id
                """
            ),
            {
                "company_name": payload.company_name,
                "contact_email": payload.email,
                "phone": payload.phone,
            },
        ).scalar_one()

        user_id = db.execute(
            text(
                """
                INSERT INTO portal_users (
                    customer_id,
                    first_name,
                    last_name,
                    display_name,
                    email,
                    phone,
                    password_hash,
                    role,
                    status
                )
                VALUES (
                    :customer_id,
                    :first_name,
                    :last_name,
                    :display_name,
                    :email,
                    :phone,
                    :password_hash,
                    'CUSTOMER_ADMIN',
                    'PENDING_VERIFICATION'
                )
                RETURNING user_id
                """
            ),
            {
                "customer_id": customer_id,
                "first_name": payload.first_name,
                "last_name": payload.last_name,
                "display_name": f"{payload.first_name} {payload.last_name}",
                "email": payload.email,
                "phone": payload.phone,
                "password_hash": hash_password(payload.password),
            },
        ).scalar_one()

        db.execute(
            text(
                """
                INSERT INTO audit_logs (
                    actor_user_id,
                    customer_id,
                    action,
                    entity_type,
                    entity_id,
                    result
                )
                VALUES (
                    :actor_user_id,
                    :customer_id,
                    'CUSTOMER_REGISTERED',
                    'portal_user',
                    :entity_id,
                    'SUCCESS'
                )
                """
            ),
            {
                "actor_user_id": user_id,
                "customer_id": customer_id,
                "entity_id": str(user_id),
            },
        )

        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        ) from exc
    except Exception:
        db.rollback()
        raise

    return RegisterResponse(
        customer_id=customer_id,
        user_id=user_id,
        email=payload.email,
        status="PENDING_VERIFICATION",
        message="Account created. Email OTP verification will be added in Week 3.",
    )
