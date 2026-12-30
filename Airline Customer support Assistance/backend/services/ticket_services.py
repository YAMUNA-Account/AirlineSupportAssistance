from database.db import get_db
from database.repository import *

AWAITING_AIRLINE_RESPONSE = "AWAITING_AIRLINE_RESPONSE"
AWAITING_CUSTOMER_RESPONSE = "AWAITING_CUSTOMER_RESPONSE"
CLOSED = "CLOSED"


def create_customer_ticket(
    name: str,
    email_id: str,
    airline_code: str,
    issue_description: str,
    issue_category: str,
    flight_number: str,
    ffp_status: str | None,
    date_of_travel: str,
) -> dict:
    
    """Creating a ticket for customer"""

    with get_db() as connection:
        connection.execute("BEGIN IMMEDIATE")
        airline = get_airline(connection, airline_code)

        if airline is None:
            raise ValueError("The airline code is invalid")

        customer = get_customer_by_email(connection, email_id)

        if customer is None:
            customer_id = create_customer(connection, name, email_id)
        else:
            customer_id = customer['id']

        sequence = connection.execute(
            "SELECT seq FROM sqlite_sequence WHERE name = 'ticket'"
        ).fetchone()

        next_ticket_id = (sequence["seq"] if sequence else 0) + 1
        ticket_number = f"SQ-{next_ticket_id + 1000}"

        ticket_id = create_ticket(
            connection,
            ticket_number,
            customer_id,
            airline_code,
            issue_description,
            issue_category,
            flight_number,
            ffp_status,
            date_of_travel,
        )

        update_ticket_status(connection, ticket_id, AWAITING_AIRLINE_RESPONSE)

        add_ticket_message(
            connection,
            ticket_id,
            "CUSTOMER",
            issue_description,
        )

        add_ticket_history(
            connection,
            ticket_id,
            None,
            AWAITING_AIRLINE_RESPONSE,
            "CUSTOMER",
            None,
        )

        ticket = get_by_ticket_id(connection, ticket_id)

    return dict(ticket)

def get_customer_ticket_details(
    ticket_number: str,
    email_id: str,
) -> dict | None:
    """Retrieve a ticket after verifying the customer's email."""

    with get_db() as connection:
        ticket = get_customer_ticket(
            connection,
            ticket_number,
            email_id,
        )

        if ticket is None:
            return None

        messages = get_ticket_messages(connection, ticket["id"])
        history = get_ticket_history(connection, ticket["id"])

    return {
        "ticket": dict(ticket),
        "messages": [dict(message) for message in messages],
        "history": [dict(item) for item in history],
    }


def add_customer_followup(
    ticket_number: str,
    email_id: str,
    message: str,
) -> bool:
    """Add a customer follow-up to an existing ticket."""

    with get_db() as connection:
        ticket = get_customer_ticket(
            connection,
            ticket_number,
            email_id,
        )

        if ticket is None:
            return False

        if ticket["status"] == CLOSED:
            raise ValueError("This ticket is already closed.")

        add_ticket_message(
            connection,
            ticket["id"],
            "CUSTOMER",
            message,
        )

        old_status = ticket["status"]

        update_ticket_status(
            connection,
            ticket["id"],
            AWAITING_AIRLINE_RESPONSE,
        )

        add_ticket_history(
            connection,
            ticket["id"],
            old_status,
            AWAITING_AIRLINE_RESPONSE,
            "CUSTOMER",
            message,
        )

    return True

def get_tickets_for_airline(
    airline_code: str,
    status: str | None = None,
) -> list[dict]:
    """Retrieve tickets assigned to an airline."""

    with get_db() as connection:
        tickets = get_airline_tickets(
            connection,
            airline_code,
            status,
        )

    return [dict(ticket) for ticket in tickets]


def submit_airline_response(
    ticket_id: int,
    airline_code: str,
    response: str,
) -> bool:
    """Save an airline response and update the ticket status."""

    with get_db() as connection:
        ticket = get_by_ticket_id(connection, ticket_id)

        if ticket is None:
            return False

        # Ensure the ticket belongs to this airline
        if ticket["airline_code"] != airline_code:
            raise PermissionError("You cannot access this airline ticket.")

        if ticket["status"] == CLOSED:
            raise ValueError("This ticket is already closed.")

        old_status = ticket["status"]

        add_ticket_message(
            connection,
            ticket_id,
            "AIRLINE",
            response,
        )

        update_ticket_status(
            connection,
            ticket_id,
            AWAITING_CUSTOMER_RESPONSE,
        )

        add_ticket_history(
            connection,
            ticket_id,
            old_status,
            AWAITING_CUSTOMER_RESPONSE,
            "AIRLINE",
            response,
        )

    return True
