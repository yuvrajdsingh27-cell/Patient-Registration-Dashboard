"""
config.py - Settings for the Hospital Patient Registration Portal.

Change these values to customise the portal for your own hospital.
"""

HOSPITAL_NAME = "Hospital Name"

# Used for registration date/time (Streamlit Cloud servers run on UTC).
TIMEZONE = "Asia/Kolkata"

# Patient IDs look like: PAT-2026-00001
PATIENT_ID_PREFIX = "PAT"

GENDERS = ["Male", "Female", "Other"]

BLOOD_GROUPS = ["Unknown", "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]

DEPARTMENTS = [
    "General Medicine",
    "Cardiology",
    "Orthopedics",
    "Pediatrics",
    "Gynecology",
    "Dermatology",
    "ENT",
    "Neurology",
    "Ophthalmology",
    "Emergency",
]

VISIT_TYPES = ["OPD (Outpatient)", "IPD (Inpatient)", "Emergency"]
