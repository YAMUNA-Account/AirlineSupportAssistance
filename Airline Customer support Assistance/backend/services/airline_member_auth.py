
# About: Creating airline member accounts, verifying passwords and creating tokens.

from database.db import get_db
from database.repository import *

from backend.core.password_token_security import (
    hash_password,
    verify_password,
    create_access_token,
)


def create_airline_member(
    airline_code: str,
    username: str,
    password: str,
) -> int:

    airline_code = airline_code.strip().upper()
    username = username.strip()

    with get_db() as connection:

        # Check whether the airline exists.
        airline = get_airline(connection, airline_code)

        if not airline:
            raise ValueError("Invalid airline code.")

        # Check whether the username already exists.
        existing_member = get_airline_member_by_username(
            connection,
            username,
        )

        if existing_member:
            raise ValueError("Username already exists.")

        # Hash password before saving.
        password_hash = hash_password(password)

        member_id = add_airline_member(
            connection,
            airline_code,
            username,
            password_hash,
        )

    return member_id


def login_airline_member(username: str, password: str):

    with get_db() as connection:
        member = get_airline_member_by_username(connection, username)

    if not member:
        return None

    if not verify_password(password, member["password_hash"]):
        return None

    token = create_access_token(
        member_id=member["id"],
        username=member["username"],
        airline_code=member["airline_code"],
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "member_id": member["id"],
        "username": member["username"],
        "airline_code": member["airline_code"],
    }
