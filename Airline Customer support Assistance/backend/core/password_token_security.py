
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from backend.core.config import (JWT_SECRET_KEY, JWT_ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES)

password_hasher = PasswordHash.recommended()

def hash_password(password: str) -> str:
    """Hash a password before storing it in the database."""
    return password_hasher.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its stored hash."""
    return password_hasher.verify(plain_password, hashed_password)

def _get_secret_key() -> str:
    if not JWT_SECRET_KEY:
        raise RuntimeError("JWT_SECRET_KEY is missing from .env")

    return JWT_SECRET_KEY

# JWT creation
def create_access_token( member_id: int, username: str, airline_code: str,expires_delta: timedelta | None = None,) -> str:
    """Generate an access token for an authenticated airline member."""

    expiry = datetime.now(timezone.utc) + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload = {
        "sub": str(member_id),
        "username": username,
        "airline_code": airline_code,
        "iat": datetime.now(timezone.utc),
        "exp": expiry,
        "token_type": "access",
    }
    token = jwt.encode(
        payload,
        _get_secret_key(),
        algorithm=JWT_ALGORITHM,
    )
    return token

def decode_access_token(token: str) -> dict:
    """Verify a JWT and return its payload."""
    payload = jwt.decode(
        token,
        _get_secret_key(),
        algorithms=[JWT_ALGORITHM],
        options={
            "require": ["exp", "iat", "sub", "airline_code", "token_type"]
        },
    )

    if payload["token_type"] != "access":
        raise jwt.InvalidTokenError("Invalid token type")

    return payload