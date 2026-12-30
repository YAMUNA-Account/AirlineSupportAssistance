from database.db import get_db
from database.repository import seed_airlines


def main():
    with get_db() as connection:
        seed_airlines(connection)

    print("Airline records inserted successfully.")


if __name__ == "__main__":
    main()