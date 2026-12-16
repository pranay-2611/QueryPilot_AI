
import sqlite3
import os
import pandas as pd

DB_PATH = "database/company.db"

def get_schema():
    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT name FROM sqlite_master
        WHERE type='table'
    """)

    tables = cursor.fetchall()

    schema = ""

    for table in tables:
        table_name = table[0]

        cursor.execute(f"PRAGMA table_info('{table_name}')")
        columns = cursor.fetchall()

        schema += f"\nTable: {table_name}\n"

        for column in columns:
            schema += f"{column[1]} ({column[2]})\n"

    conn.close()

    return schema

def execute_query(query):

    if not os.path.exists(DB_PATH):
        raise ValueError("Database not found. Run setup_db.py first.")

    conn = sqlite3.connect(
        f"file:{os.path.abspath(DB_PATH)}?mode=ro",
        uri=True
    )

    allowed_actions = {
        sqlite3.SQLITE_SELECT,
        sqlite3.SQLITE_READ,
        sqlite3.SQLITE_FUNCTION
    }

    def authorizer(action, arg1, arg2, db_name, trigger):
        if action in allowed_actions:
            return sqlite3.SQLITE_OK

        return sqlite3.SQLITE_DENY

    conn.set_authorizer(authorizer)

    # Stop queries that run for too long.
    conn.set_progress_handler(
        lambda: 1,
        500000
    )

    try:
        query = query.strip()

        if not query:
            raise ValueError("Empty SQL query.")

        if query.endswith(";"):
            query = query[:-1].strip()

        first_word = query.split()[0].upper()

        if first_word not in ("SELECT", "WITH"):
            raise ValueError("Only SELECT queries are allowed.")

        df = pd.read_sql_query(query, conn)

        return df

    finally:
        conn.close()