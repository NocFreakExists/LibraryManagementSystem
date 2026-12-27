import os
from pathlib import Path

# Edit these settings or set the corresponding environment variables.
DB = {
    "host": os.getenv("LIBRARY_DB_HOST", "localhost"),
    "port": int(os.getenv("LIBRARY_DB_PORT", "3306")),
    "user": os.getenv("LIBRARY_DB_USER", "root"),
    "password": os.getenv("LIBRARY_DB_PASSWORD", ""),
    "database": os.getenv("LIBRARY_DB_NAME", "school_lms"),
}
LOAN_DAYS = 14
GRACE_DAYS = 0
DAILY_FINE = "2.00"
MAX_RENEWALS = 1
LOWER_CLASS_LIMIT = 2
UPPER_CLASS_LIMIT = 3
