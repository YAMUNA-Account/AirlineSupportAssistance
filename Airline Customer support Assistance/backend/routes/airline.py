from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
import jwt
from backend.core.password_token_security import decode_access_token
from backend.services.ticket_services import *

router = APIRouter(
    prefix="/airline",
    tags=["Airline Member"],
)

bearer_scheme = HTTPBearer()

def get_current_airline_member(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),) -> dict:
    try:
        payload = decode_access_token(credentials.credentials)
        member_id = payload.get("sub")
        airline_code = payload.get("airline_code")

        if not member_id or not airline_code:
            raise jwt.InvalidTokenError("Missing member information")

        return {
            "member_id": int(member_id),
            "username": payload["username"],
            "airline_code": airline_code,
        }

    except (jwt.InvalidTokenError, ValueError, KeyError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        )

class AirlineResponseRequest(BaseModel):
    response: str = Field(min_length=5, max_length=3000)

@router.get("/tickets")
def airline_tickets_endpoint(
    status_filter: str | None = None,
    member: dict = Depends(get_current_airline_member),
):
    """Return tickets belonging only to the logged-in member's airline."""

    return get_tickets_for_airline(
        airline_code=member["airline_code"],
        status=status_filter,
    )

@router.post("/tickets/{ticket_id}/response")
def airline_response_endpoint(
    ticket_id: int,
    request: AirlineResponseRequest,
    member: dict = Depends(get_current_airline_member),
):
    """Submit an airline response to an assigned ticket."""

    try:
        result = submit_airline_response(
            ticket_id=ticket_id,
            airline_code=member["airline_code"],
            response=request.response,
        )

        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket not found.",
            )

        return {
            "message": "Airline response submitted successfully",
            "ticket_id": ticket_id,
            "status": "AWAITING_CUSTOMER_RESPONSE",
        }

    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot access this airline ticket.",
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )