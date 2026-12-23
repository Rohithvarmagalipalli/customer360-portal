from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Hash a password with Argon2. Never store the raw password."""
    return password_hash.hash(password)


def verify_password(password: str, stored_hash: str) -> bool:
    """Check a login password against its stored hash."""
    return password_hash.verify(password, stored_hash)
