from datetime import date

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr, Field

from backend.services.ticket_services import *

router = APIRouter(
    prefix="/customers",
    tags=["Customer Support"],
)

class TicketCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email_id: EmailStr
    airline_code: str = Field(min_length=2, max_length=2)
    issue_description: str = Field(min_length=10, max_length=3000)
    issue_category: str
    flight_number: str = Field(min_length=3, max_length=8)
    ffp_status: str | None = None
    date_of_travel: date

class TicketLookupRequest(BaseModel):
    ticket_number: str
    email_id: EmailStr

class CustomerFollowupRequest(BaseModel):
    ticket_number: str
    email_id: EmailStr
    message: str = Field(min_length=5, max_length=3000)


@router.post("/tickets", status_code=status.HTTP_201_CREATED)
def create_ticket_endpoint(request: TicketCreateRequest):
    try:
        ticket = create_customer_ticket(
            name=request.name,
            email_id=str(request.email_id),
            airline_code=request.airline_code.upper(),
            issue_description=request.issue_description,
            issue_category=request.issue_category.upper(),
            flight_number=request.flight_number.upper(),
            ffp_status=request.ffp_status,
            date_of_travel=request.date_of_travel.isoformat(),
        )
        return {
            "message": "Ticket created successfully",
            "ticket_number": ticket.get('ticket_number'),
            "status": ticket["status"],
        }
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.post("/tickets/lookup")
def lookup_ticket_endpoint(request: TicketLookupRequest):

    result = get_customer_ticket_details(
        ticket_number=request.ticket_number,
        email_id=str(request.email_id),
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found.",
        )

    return result

@router.post("/tickets/followup")
def customer_followup_endpoint(request: CustomerFollowupRequest):

    try:
        result = add_customer_followup(
            ticket_number=request.ticket_number,
            email_id=str(request.email_id),
            message=request.message,
        )

        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket not found.",
            )

        return {
            "message": "Follow-up added successfully",
            "ticket_number": request.ticket_number,
            "status": "AWAITING_AIRLINE_RESPONSE",
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )