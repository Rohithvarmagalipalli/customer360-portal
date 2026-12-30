from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from datetime import datetime, timedelta, timezone

from app.database import get_db
from app.email_service import send_otp_email
from app.schemas import (
    CurrentUserResponse,
    LoginStartRequest,
    LoginStartResponse,
    LoginVerifyRequest,
    LoginVerifyResponse,
    RegisterRequest,
    RegisterResponse,
)
from app.security import (
    generate_otp_code,
    generate_session_token,
    hash_otp_code,
    hash_password,
    hash_session_token,
    verify_otp_code,
    verify_password,
)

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
                INSERT INTO patients (
                    user_id, customer_id, first_name, last_name, phone, email, status
                ) VALUES (
                    :user_id, :customer_id, :first_name, :last_name, :phone, :email, 'PENDING'
                )
                ON CONFLICT (user_id) DO NOTHING
                """
            ),
            {
                "user_id": user_id,
                "customer_id": customer_id,
                "first_name": payload.first_name,
                "last_name": payload.last_name,
                "phone": payload.phone,
                "email": payload.email,
            },
        )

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
        message="Patient account created. Login with password and email OTP to activate it.",
    )



@router.post("/login/start", response_model=LoginStartResponse)
def start_login(
    payload: LoginStartRequest,
    db: Session = Depends(get_db),
) -> LoginStartResponse:
    """Verify email + password, then email a one-time login code."""
    user = db.execute(
        text(
            """
            SELECT user_id, customer_id, email, password_hash, role, status
            FROM portal_users
            WHERE lower(email) = :email
            LIMIT 1
            """
        ),
        {"email": payload.email},
    ).mappings().first()

    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if user["status"] in ("SUSPENDED", "DISABLED"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account is not allowed to log in.",
        )

    # Basic resend cooldown: do not create another LOGIN OTP within 60 seconds.
    recent_otp = db.execute(
        text(
            """
            SELECT otp_id
            FROM otp_challenges
            WHERE user_id = :user_id
              AND purpose = 'LOGIN'
              AND used_at IS NULL
              AND created_at > now() - interval '60 seconds'
            ORDER BY created_at DESC
            LIMIT 1
            """
        ),
        {"user_id": user["user_id"]},
    ).first()

    if recent_otp:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Please wait 60 seconds before requesting another OTP.",
        )

    otp_code = generate_otp_code()
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)

    db.execute(
        text(
            """
            INSERT INTO otp_challenges (
                user_id,
                purpose,
                otp_hash,
                expires_at,
                max_attempts
            )
            VALUES (
                :user_id,
                'LOGIN',
                :otp_hash,
                :expires_at,
                5
            )
            """
        ),
        {
            "user_id": user["user_id"],
            "otp_hash": hash_otp_code(user["user_id"], otp_code),
            "expires_at": expires_at,
        },
    )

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
                'LOGIN_OTP_SENT',
                'portal_user',
                :entity_id,
                'SUCCESS'
            )
            """
        ),
        {
            "actor_user_id": user["user_id"],
            "customer_id": user["customer_id"],
            "entity_id": str(user["user_id"]),
        },
    )
    db.commit()

    try:
        send_otp_email(user["email"], otp_code)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="OTP was created but email delivery failed. Check Mailpit/SMTP settings.",
        ) from exc

    return LoginStartResponse(
        message="OTP sent to your email.",
        otp_expires_in_seconds=300,
    )


@router.post("/login/verify", response_model=LoginVerifyResponse)
def verify_login(
    payload: LoginVerifyRequest,
    db: Session = Depends(get_db),
) -> LoginVerifyResponse:
    """Verify the emailed OTP and create a login session."""
    user = db.execute(
        text(
            """
            SELECT user_id, customer_id, email, role, status
            FROM portal_users
            WHERE lower(email) = :email
            LIMIT 1
            """
        ),
        {"email": payload.email},
    ).mappings().first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or OTP.",
        )

    challenge = db.execute(
        text(
            """
            SELECT otp_id, otp_hash, expires_at, attempt_count, max_attempts
            FROM otp_challenges
            WHERE user_id = :user_id
              AND purpose = 'LOGIN'
              AND used_at IS NULL
            ORDER BY created_at DESC
            LIMIT 1
            """
        ),
        {"user_id": user["user_id"]},
    ).mappings().first()

    if not challenge:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No active OTP found. Start login again.",
        )

    if challenge["expires_at"] <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="OTP expired. Start login again.",
        )

    if challenge["attempt_count"] >= challenge["max_attempts"]:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many OTP attempts. Start login again.",
        )

    if not verify_otp_code(user["user_id"], payload.otp_code, challenge["otp_hash"]):
        db.execute(
            text(
                """
                UPDATE otp_challenges
                SET attempt_count = attempt_count + 1
                WHERE otp_id = :otp_id
                """
            ),
            {"otp_id": challenge["otp_id"]},
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid OTP.",
        )

    session_token = generate_session_token()
    session_expires_at = datetime.now(timezone.utc) + timedelta(days=7)

    db.execute(
        text(
            """
            UPDATE otp_challenges
            SET used_at = now()
            WHERE otp_id = :otp_id
            """
        ),
        {"otp_id": challenge["otp_id"]},
    )

    db.execute(
        text(
            """
            UPDATE portal_users
            SET status = 'ACTIVE',
                email_verified_at = COALESCE(email_verified_at, now()),
                last_login_at = now(),
                updated_at = now()
            WHERE user_id = :user_id
            """
        ),
        {"user_id": user["user_id"]},
    )

    db.execute(
        text(
            """
            UPDATE customers
            SET status = 'ACTIVE',
                updated_at = now()
            WHERE customer_id = :customer_id
              AND status = 'PENDING'
            """
        ),
        {"customer_id": user["customer_id"]},
    )

    db.execute(
        text(
            """
            INSERT INTO sessions (
                user_id,
                refresh_token_hash,
                device_summary,
                expires_at
            )
            VALUES (
                :user_id,
                :refresh_token_hash,
                'Local development login',
                :expires_at
            )
            """
        ),
        {
            "user_id": user["user_id"],
            "refresh_token_hash": hash_session_token(session_token),
            "expires_at": session_expires_at,
        },
    )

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
                'LOGIN_OTP_VERIFIED',
                'portal_user',
                :entity_id,
                'SUCCESS'
            )
            """
        ),
        {
            "actor_user_id": user["user_id"],
            "customer_id": user["customer_id"],
            "entity_id": str(user["user_id"]),
        },
    )
    db.commit()

    return LoginVerifyResponse(
        access_token=session_token,
        user_id=user["user_id"],
        customer_id=user["customer_id"],
        email=user["email"],
        role=user["role"],
        status="ACTIVE",
    )



@router.get("/me", response_model=CurrentUserResponse)
def current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> CurrentUserResponse:
    """Return the logged-in user for the frontend dashboard."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing bearer token.",
        )

    token = authorization.split(" ", 1)[1].strip()
    user = db.execute(
        text(
            """
            SELECT
                u.user_id,
                u.customer_id,
                c.company_name,
                u.first_name,
                u.last_name,
                u.display_name,
                u.email,
                u.phone,
                u.role,
                u.status
            FROM sessions s
            JOIN portal_users u ON u.user_id = s.user_id
            JOIN customers c ON c.customer_id = u.customer_id
            WHERE s.refresh_token_hash = :token_hash
              AND s.revoked_at IS NULL
              AND s.expires_at > now()
            LIMIT 1
            """
        ),
        {"token_hash": hash_session_token(token)},
    ).mappings().first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session.",
        )

    return CurrentUserResponse(**dict(user))
