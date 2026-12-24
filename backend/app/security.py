from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Hash a password with Argon2. Never store the raw password."""
    return password_hash.hash(password)


def verify_password(password: str, stored_hash: str) -> bool:
    """Check a login password against its stored hash."""
    return password_hash.verify(password, stored_hash)


import hashlib
import hmac
import secrets


def generate_otp_code() -> str:
    """Generate a cryptographically secure 6-digit OTP."""
    return f"{secrets.randbelow(1_000_000):06d}"


def hash_otp_code(user_id: object, otp_code: str) -> str:
    """Hash an OTP with the user id as context.

    The database stores only this hash, never the raw OTP.
    """
    value = f"{user_id}:{otp_code}".encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def verify_otp_code(user_id: object, otp_code: str, stored_hash: str) -> bool:
    return hmac.compare_digest(hash_otp_code(user_id, otp_code), stored_hash)


def generate_session_token() -> str:
    return secrets.token_urlsafe(48)


def hash_session_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
