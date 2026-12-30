-- TABLE CREATION

PRAGMA foreign_keys = ON;

-- AIRLINE
CREATE TABLE IF NOT EXISTS airline (
    airline_code TEXT PRIMARY KEY,
    airline_name TEXT NOT NULL UNIQUE
);


-- CUSTOMER
CREATE TABLE IF NOT EXISTS customer (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL,
    email_id   TEXT NOT NULL UNIQUE COLLATE NOCASE,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);


-- AIRLINE MEMBER
CREATE TABLE IF NOT EXISTS airline_member (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    airline_code  TEXT NOT NULL,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,

    FOREIGN KEY (airline_code) REFERENCES airline(airline_code)
);


-- TICKET
CREATE TABLE IF NOT EXISTS ticket (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_number    TEXT NOT NULL UNIQUE,
    customer_id      INTEGER NOT NULL,
    airline_code     TEXT NOT NULL,
    issue_description TEXT NOT NULL,
    issue_category   TEXT NOT NULL,
    flight_number    TEXT,
    ffp_status       TEXT,
    date_of_travel   TEXT,
    status           TEXT NOT NULL DEFAULT 'NEW',

    FOREIGN KEY (customer_id)
        REFERENCES customer(id),

    FOREIGN KEY (airline_code)
        REFERENCES airline(airline_code)
);


-- TICKET MESSAGES
CREATE TABLE IF NOT EXISTS ticket_messages (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id   INTEGER NOT NULL,
    sender_type TEXT NOT NULL
                CHECK (sender_type IN ('CUSTOMER', 'AIRLINE', 'SYSTEM')),
    messages    TEXT NOT NULL,
    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),

    FOREIGN KEY (ticket_id)
        REFERENCES ticket(id)
);


-- TICKET HISTORY
CREATE TABLE IF NOT EXISTS ticket_history (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id        INTEGER NOT NULL,
    old_status       TEXT,
    new_status       TEXT NOT NULL,
    changed_at       TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
    changed_by       TEXT NOT NULL,
    changed_response TEXT,

    FOREIGN KEY (ticket_id)
        REFERENCES ticket(id)
);


-- INDEXES
CREATE INDEX IF NOT EXISTS idx_ticket_customer
ON ticket(customer_id);

CREATE INDEX IF NOT EXISTS idx_ticket_airline
ON ticket(airline_code);

CREATE INDEX IF NOT EXISTS idx_ticket_status
ON ticket(status);

CREATE INDEX IF NOT EXISTS idx_messages_ticket
ON ticket_messages(ticket_id);

CREATE INDEX IF NOT EXISTS idx_history_ticket
ON ticket_history(ticket_id);
