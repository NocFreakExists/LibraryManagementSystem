from contextlib import contextmanager
import mysql.connector
from config import DB

@contextmanager
def connection():
    conn = mysql.connector.connect(**DB, connection_timeout=5)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def query(sql, params=()):
    with connection() as conn:
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(sql, params)
            return cur.fetchall()
        finally:
            cur.close()

def execute(sql, params=()):
    with connection() as conn:
        cur = conn.cursor()
        try:
            cur.execute(sql, params)
            return cur.lastrowid
        finally:
            cur.close()
