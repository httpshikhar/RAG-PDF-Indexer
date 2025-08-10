import psycopg2
from config import (
    POSTGRES_DB,
    POSTGRES_USER,
    POSTGRES_PASSWORD,
    POSTGRES_HOST,
    POSTGRES_PORT,
)

def get_db_connection():
    """Establishes a connection to the PostgreSQL database."""
    conn = psycopg2.connect(
        dbname=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
    )
    return conn


def init_db():
    """Initializes the database and creates the processed_files table if it doesn't exist."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS processed_files (
            id SERIAL PRIMARY KEY,
            file_path TEXT UNIQUE NOT NULL,
            processed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
        );
        """
    )
    conn.commit()
    cur.close()
    conn.close()


def is_file_processed(file_path: str) -> bool:
    """Checks if a file has already been processed."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM processed_files WHERE file_path = %s", (file_path,))
    result = cur.fetchone()
    cur.close()
    conn.close()
    return result is not None


def mark_file_as_processed(file_path: str):
    """Marks a file as processed in the database."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO processed_files (file_path) VALUES (%s)", (file_path,))
    conn.commit()
    cur.close()
    conn.close()


def clear_processed_files():
    """Clears all records from the processed_files table."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("TRUNCATE TABLE processed_files RESTART IDENTITY;")
    conn.commit()
    cur.close()
    conn.close()
    print("Cleared the 'processed_files' table.")