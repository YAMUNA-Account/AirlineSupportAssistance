#All the SQL queris like creting customer and get by id and get by email and creating airline member, ticket...

from database.db import get_db

#CUSTOMER
def create_customer(connection, name, email_id):
    cursor = connection.execute(
        "INSERT INTO customer(name,email_id) Values (?,?)",(name,email_id)
    )
    return cursor.lastrowid

def get_customer_by_id(connection, id):
    return connection.execute(
        "SELECT * from customer WHERE customer.id = ?",(id,)
    ).fetchone()

def get_customer_by_email(connection, email_id):
    return connection.execute(
        "SELECT * from customer WHERE customer.email_id = ? COLLATE NOCASE",(email_id,)
    ).fetchone()

#AIRLINE
def get_airline(connection, airline_code):
    return connection.execute(
        "SELECT airline_name from airline WHERE airline.airline_code = ?",(airline_code,)
    ).fetchone()

def get_all_airlines(connection):
    return connection.execute(
        "SELECT * FROM airline ORDER BY airline_name"
    ).fetchall()

#AIRLINE MEMBER
def add_airline_member(connection,airline_code,username, password_hash):
    cursor = connection.execute(
        "INSERT INTO airline_member(airline_code,username, password_hash) VALUES(?,?,?)",(airline_code,username, password_hash)
    )
    return cursor.lastrowid

def get_airline_member_by_username(connection, username):
    return connection.execute(
        """
        SELECT * FROM airline_member
        WHERE username = ? COLLATE NOCASE
        """,
        (username,)
    ).fetchone()

#TICKET

def create_ticket(connection, ticket_number, customer_id, airline_code, issue_description, issue_category, flight_number, ffp_status, date_of_travel):
    cursor = connection.execute(
        """
        INSERT INTO ticket (ticket_number, customer_id, airline_code, issue_description, issue_category, flight_number, ffp_status, date_of_travel)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",(ticket_number, customer_id, airline_code, issue_description, issue_category, flight_number, ffp_status, date_of_travel) 
    )
    return cursor.lastrowid

def get_by_ticket_id(connection, ticket_id):
    return connection.execute(
        """ SELECT t.*, c.name AS customer_name, c.email_id AS customer_email, a.airline_name
        FROM ticket t
        JOIN customer c on t.customer_id = c.id
        JOIN airline a on t.airline_code = a.airline_code
        WHERE t.id = ?""", (ticket_id,)
    ).fetchone()

def get_by_ticket_number(connection, ticket_number):
    return connection.execute(
        """ SELECT t.*, c.name AS customer_name, c.email_id AS customer_email, a.airline_name
        FROM ticket t
        JOIN customer c on t.customer_id = c.id
        JOIN airline a on t.airline.airline_code = a.airline_code
        WHERE t.ticket_number = ?""", (ticket_number,)
    ).fetchone()

def get_customer_ticket(connection, ticket_number, email_id):
    return connection.execute(
        """
        SELECT t.*, c.name AS customer_name,
               c.email_id AS customer_email,
               a.airline_name
        FROM ticket t
        JOIN customer c ON t.customer_id = c.id
        JOIN airline a ON t.airline_code = a.airline_code
        WHERE t.ticket_number = ?
        AND c.email_id = ? COLLATE NOCASE
        """,
        (ticket_number, email_id)
    ).fetchone()


def get_airline_tickets(connection, airline_code, status=None):
    query = """
        SELECT t.*, c.name AS customer_name,
               c.email_id AS customer_email
        FROM ticket t
        JOIN customer c ON t.customer_id = c.id
        WHERE t.airline_code = ?
    """
    params = [airline_code]
    if status:
        query += " AND t.status = ?"
        params.append(status)

    query += " ORDER BY t.id DESC"

    return connection.execute(query, params).fetchall()


# Ticket message 

def add_ticket_message(connection, ticket_id, sender_type, message):
    cursor = connection.execute(
        """
        INSERT INTO ticket_messages (
            ticket_id, sender_type, messages
        )
        VALUES (?, ?, ?)
        """,
        (ticket_id, sender_type, message)
    )

    return cursor.lastrowid


def get_ticket_messages(connection, ticket_id):
    return connection.execute(
        """
        SELECT * FROM ticket_messages
        WHERE ticket_id = ?
        ORDER BY id
        """,
        (ticket_id,)
    ).fetchall()


# Ticket history 

def add_ticket_history(connection, ticket_id, old_status, new_status, changed_by, changed_response=None):
    cursor = connection.execute(
        """
        INSERT INTO ticket_history (ticket_id, old_status, new_status, changed_by, changed_response)
        VALUES (?, ?, ?, ?, ?)
        """,
        (ticket_id, old_status, new_status, changed_by, changed_response)
    )
    return cursor.lastrowid


def get_ticket_history(connection, ticket_id):
    return connection.execute(
        """
        SELECT * FROM ticket_history
        WHERE ticket_id = ?
        ORDER BY id
        """,
        (ticket_id,)
    ).fetchall()


# Ticket status update

def update_ticket_status(connection, ticket_id, new_status):
    cursor = connection.execute(
        """
        UPDATE ticket
        SET status = ?
        WHERE id = ?
        """,
        (new_status, ticket_id)
    )

    return cursor.rowcount



def seed_airlines(connection):
    airlines = [
        ("A3", "Aegean Airlines"),
        ("AC", "Air Canada"),
        ("CA", "Air China"),
        ("AI", "Air India"),
        ("NZ", "Air New Zealand"),
        ("NH", "ANA"),
        ("OZ", "Asiana Airlines"),
        ("OS", "Austrian Airlines"),
        ("AV", "Avianca"),
        ("CM", "Copa Airlines"),
        ("OU", "Croatia Airlines"),
        ("MS", "EgyptAir"),
        ("ET", "Ethiopian Airlines"),
        ("BR", "EVA Air"),
        ("LO", "LOT Polish Airlines"),
        ("LH", "Lufthansa"),
        ("SK", "Scandinavian Airlines"),
        ("ZH", "Shenzhen Airlines"),
        ("SQ", "Singapore Airlines"),
        ("SA", "South African Airways"),
        ("LX", "SWISS"),
        ("TP", "TAP Air Portugal"),
        ("TG", "Thai Airways"),
        ("TK", "Turkish Airlines"),
        ("UA", "United Airlines"),
    ]

    connection.executemany(
        """
        INSERT OR IGNORE INTO airline (airline_code, airline_name)
        VALUES (?, ?)
        """,
        airlines,
    )