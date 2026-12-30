#About: get the connection, initialize the db by executing the script from schema.sql

from pathlib import Path
from contextlib import contextmanager
import sqlite3

DB_PATH = Path(__file__).parent/"data"/"airlinesupport.db"
SCHEMA_PATH = Path(__file__).parent/"schema.sql"

def get_connection():
    #To create Data folder
    DB_PATH.parent.mkdir(parents=True,exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    #Normally it will return the query result as tuple, so we give Row to make it return into columns and access using column name
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def initialize_database():
    if not SCHEMA_PATH.exists():
        return ValueError("Schema file not exist")

    connection = get_connection()
    try:
        with open(SCHEMA_PATH, 'r', encoding='utf-8') as schema_file:
            schema = schema_file.read()
        connection.executescript(schema)
        connection.commit()
    except:
        connection.rollback()
        raise
    finally:
        connection.close()

@contextmanager
def get_db():
    connection = get_connection()
    try:
        yield connection
        connection.commit()
    except:
        connection.rollback()
        raise
    finally:
        connection.close()

if __name__ == "__main__":
    initialize_database()
    print(f"Database initialized successfully: {DB_PATH}")