"""
database.py - SQLite storage for the Hospital Patient Registration Portal.

All database code lives here, so app.py only deals with the user interface.
SQLite is built into Python, so no database server is needed.
"""

import sqlite3
import uuid
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo

import pandas as pd

import config

DB_PATH = Path(__file__).resolve().parent / "data" / "patients.db"
TZ = ZoneInfo(config.TIMEZONE)

# Patient fields entered on the form (patient_id and registered_at are automatic)
FIELDS = [
    "full_name",
    "gender",
    "dob",
    "phone",
    "email",
    "address",
    "blood_group",
    "department",
    "doctor",
    "visit_type",
    "symptoms",
    "emergency_name",
    "emergency_phone",
]


def now() -> datetime:
    """Current date and time in the hospital's time zone."""
    return datetime.now(TZ)


@contextmanager
def get_connection():
    """Open the database, commit on success, and always close it."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    """Create the patients table if it does not exist yet."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS patients (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id      TEXT UNIQUE NOT NULL,
                full_name       TEXT NOT NULL,
                gender          TEXT,
                dob             TEXT,
                phone           TEXT NOT NULL,
                email           TEXT,
                address         TEXT,
                blood_group     TEXT,
                department      TEXT,
                doctor          TEXT,
                visit_type      TEXT,
                symptoms        TEXT,
                emergency_name  TEXT,
                emergency_phone TEXT,
                registered_at   TEXT NOT NULL
            )
            """
        )


def calculate_age(dob_text: Optional[str]) -> Optional[int]:
    """Age in completed years from an ISO date string (YYYY-MM-DD)."""
    if not dob_text:
        return None
    dob = date.fromisoformat(dob_text)
    today = now().date()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def add_patient(data: dict) -> str:
    """Save a new patient and return the generated Patient ID."""
    timestamp = now()
    columns = FIELDS + ["patient_id", "registered_at"]
    values = [data.get(field, "") for field in FIELDS] + [
        f"TMP-{uuid.uuid4().hex}",  # replaced below once the row number is known
        timestamp.strftime("%Y-%m-%d %H:%M:%S"),
    ]
    with get_connection() as conn:
        cursor = conn.execute(
            f"INSERT INTO patients ({', '.join(columns)}) "
            f"VALUES ({', '.join(['?'] * len(columns))})",
            values,
        )
        row_id = cursor.lastrowid
        patient_id = f"{config.PATIENT_ID_PREFIX}-{timestamp.year}-{row_id:05d}"
        conn.execute("UPDATE patients SET patient_id = ? WHERE id = ?", (patient_id, row_id))
    return patient_id


def get_patient(patient_id: str) -> Optional[dict]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM patients WHERE patient_id = ?", (patient_id,)
        ).fetchone()
    return dict(row) if row else None


def get_all_patients() -> pd.DataFrame:
    """All patients, newest first, with an extra 'age' column."""
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
    if not rows:
        return pd.DataFrame(columns=["patient_id", *FIELDS, "registered_at", "age"])
    df = pd.DataFrame([dict(row) for row in rows]).drop(columns=["id"])
    df["age"] = df["dob"].apply(calculate_age).astype("Int64")
    return df
