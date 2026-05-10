import sqlite3  # built-in SQLite database support
from datetime import datetime  # for timestamping each search
from pathlib import Path  # for building file paths in a cross-platform way

DEFAULT_DB_PATH = Path(__file__).parent / "stock_app.db"  # database file next to this module


def _connect(path):
    conn = sqlite3.connect(str(path))  # open a connection to the SQLite file
    conn.execute("PRAGMA foreign_keys = ON")  # enforce foreign-key behavior if used later
    return conn  # return the active connection object


def init_db(path=DEFAULT_DB_PATH):
    with _connect(path) as conn:  # connect and ensure the file is created if needed
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_symbol TEXT NOT NULL,
                search_date TEXT NOT NULL
            )
            """
        )  # create the table only if it does not already exist


def record_search(symbol, path=DEFAULT_DB_PATH):
    with _connect(path) as conn:  # open the database connection for insertion
        conn.execute(
            "INSERT INTO search_history (stock_symbol, search_date) VALUES (?, ?)",
            (symbol.upper().strip(), datetime.now().isoformat(timespec="seconds")),
        )  # store normalized symbol and current timestamp


def recent_searches(limit=10, path=DEFAULT_DB_PATH):
    with _connect(path) as conn:  # open connection to read recent history
        rows = conn.execute(
            "SELECT stock_symbol, search_date FROM search_history "
            "ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()  # fetch the most recent records by insertion order
    return rows  # return raw rows as a list of tuples


def distinct_recent_symbols(limit=10, path=DEFAULT_DB_PATH):
    with _connect(path) as conn:  # open connection to read distinct recent symbols
        rows = conn.execute(
            """
            SELECT stock_symbol, MAX(search_date) AS last_seen
            FROM search_history
            GROUP BY stock_symbol
            ORDER BY last_seen DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()  # fetch unique symbols sorted by most recent search time
    return rows  # return the distilled recent symbol list
