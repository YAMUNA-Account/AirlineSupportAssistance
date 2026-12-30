
import os
import requests


API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
)

TIMEOUT = 120


def make_request(method, endpoint, data=None, token=None):

    url = f"{API_BASE_URL}{endpoint}"

    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        response = requests.request(
            method=method,
            url=url,
            json=data,
            headers=headers,
            timeout=TIMEOUT
        )

        response.raise_for_status()
        return response.json()

    except requests.exceptions.HTTPError as error:
        try:
            detail = error.response.json().get(
                "detail",
                "API request failed."
            )
        except ValueError:
            detail = "API request failed."

        raise RuntimeError(detail) from error

    except requests.exceptions.ConnectionError as error:
        raise RuntimeError(
            "Cannot connect to the backend. "
            "Please ensure FastAPI is running."
        ) from error

    except requests.exceptions.Timeout as error:
        raise RuntimeError(
            "The backend request timed out."
        ) from error


# CUSTOMER OPERATIONS

def ask_assistant(question):

    return make_request(
        "POST",
        "/assistant/ask",
        {"question": question}
    )


def create_customer_ticket(ticket_data):

    return make_request(
        "POST",
        "/customers/tickets",
        ticket_data
    )


def lookup_customer_ticket(ticket_number, email_id):

    return make_request(
        "POST",
        "/customers/tickets/lookup",
        {
            "ticket_number": ticket_number,
            "email_id": email_id
        }
    )


def add_customer_followup(ticket_number, email_id, message):

    return make_request(
        "POST",
        "/customers/tickets/followup",
        {
            "ticket_number": ticket_number,
            "email_id": email_id,
            "message": message
        }
    )


# AIRLINE MEMBER OPERATIONS

def airline_member_login(username, password):

    return make_request(
        "POST",
        "/auth/login",
        {
            "username": username,
            "password": password
        }
    )


def get_airline_tickets(token, status=None):

    endpoint = "/airline/tickets"

    if status:
        endpoint += f"?status={status}"

    return make_request(
        "GET",
        endpoint,
        token=token
    )


def submit_airline_response(ticket_id, token, response):

    return make_request(
        "POST",
        f"/airline/tickets/{ticket_id}/response",
        {"response": response},
        token=token
    )


def airline_member_signup(airline_code, username, password):

    return make_request(
        method="POST",
        endpoint="/auth/signup",
        data={
            "airline_code": airline_code,
            "username": username,
            "password": password,
        },
    )