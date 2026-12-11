
# Import SQLite for local database management.
import sqlite3

# Import Path to locate the database file.
from pathlib import Path


# Store the database in the main project directory.
DATABASE = Path(__file__).resolve().parent / "password_manager.db"


# Establish a connection to the SQLite database.
def get_connection():

    connection = sqlite3.connect(DATABASE)

    # Allow database columns to be accessed by their names.
    connection.row_factory = sqlite3.Row

    # Enable foreign key constraints.
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# Create the database tables if they do not already exist.
def initialize_database():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Create the users table.
        # Master passwords are stored as hashes, not plain text.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash BLOB NOT NULL,
                auth_salt BLOB NOT NULL,
                encryption_salt BLOB NOT NULL
            )
        """)

        # Create the passwords table.
        # Each saved credential belongs to a registered user.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                website BLOB NOT NULL,
                username BLOB NOT NULL,
                password BLOB NOT NULL,
                notes BLOB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        # Save the database changes.
        connection.commit()

        print("Database initialized successfully.")

    finally:

        # Close the connection even if an error occurs.
        connection.close()


# Allow the database to be initialized independently.
if __name__ == "__main__":
    initialize_database()
