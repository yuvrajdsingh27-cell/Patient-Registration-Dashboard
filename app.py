"""
app.py - Hospital Patient Registration Portal (Streamlit)

Two tabs:
    1. Patient Registration - register a new patient and download the slip
    2. Analytics            - charts and figures about registered patients

Run locally:
    pip install -r requirements.txt
    streamlit run app.py
"""

import hmac
import re
from datetime import date, datetime

import pandas as pd
import streamlit as st

import config
import database as db

st.set_page_config(
    page_title=f"{config.HOSPITAL_NAME} | Patient Registration",
    page_icon="🏥",
    layout="wide",
)

db.init_db()

PHONE_PATTERN = re.compile(r"^\d{10}$")
EMAIL_PATTERN = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")

# Database column -> label used in tables and the CSV download
COLUMN_LABELS = {
    "patient_id": "Patient ID",
    "full_name": "Name",
    "gender": "Gender",
    "age": "Age",
    "dob": "Date of Birth",
    "phone": "Mobile",
    "email": "Email",
    "address": "Address",
    "blood_group": "Blood Group",
    "department": "Department",
    "doctor": "Doctor",
    "visit_type": "Visit Type",
    "symptoms": "Reason for Visit",
    "emergency_name": "Emergency Contact",
    "emergency_phone": "Emergency Number",
    "registered_at": "Registered On",
}
TABLE_COLUMNS = ["patient_id", "full_name", "gender", "age", "phone",
                 "department", "visit_type", "registered_at"]


# =================================================================== login
def get_app_password():
    """Staff password from Streamlit secrets, or None if no password is set."""
    try:
        return st.secrets.get("APP_PASSWORD")
    except Exception:  # no secrets file -> portal is open
        return None


def check_login() -> bool:
    password = get_app_password()
    if not password or st.session_state.get("logged_in"):
        return True

    _, middle, _ = st.columns([1, 2, 1])
    with middle:
        st.title("🏥 Staff Login")
        st.caption(config.HOSPITAL_NAME)
        with st.form("login_form"):
            entered = st.text_input("Password", type="password")
            if st.form_submit_button("Login", type="primary"):
                if hmac.compare_digest(entered.encode(), str(password).encode()):
                    st.session_state.logged_in = True
                    st.rerun()
                else:
                    st.error("Incorrect password. Please try again.")
    return False


# ================================================================= helpers
def format_date(iso_text: str) -> str:
    return date.fromisoformat(iso_text).strftime("%d/%m/%Y") if iso_text else "-"


def format_datetime(text: str) -> str:
    if not text:
        return "-"
    return datetime.strptime(text, "%Y-%m-%d %H:%M:%S").strftime("%d %b %Y, %I:%M %p")


def validate(data: dict) -> list:
    errors = []
    if len(data["full_name"]) < 2:
        errors.append("Full name is required.")
    if not data["dob"]:
        errors.append("Date of birth is required.")
    if not PHONE_PATTERN.match(data["phone"]):
        errors.append("Mobile number must be exactly 10 digits.")
    if data["email"] and not EMAIL_PATTERN.match(data["email"]):
        errors.append("Email address is not valid.")
    if data["emergency_phone"] and not PHONE_PATTERN.match(data["emergency_phone"]):
        errors.append("Emergency contact number must be exactly 10 digits.")
    return errors


def registration_form_fields(key_prefix: str) -> dict:
    """Inputs of the registration form. Must be called inside st.form()."""

    def key(name):
        return f"{key_prefix}_{name}"

    st.markdown("##### 👤 Personal details")
    c1, c2, c3 = st.columns(3)
    full_name = c1.text_input("Full name *", key=key("name"))
    gender = c2.selectbox("Gender *", config.GENDERS, key=key("gender"))
    dob = c3.date_input(
        "Date of birth *",
        value=None,
        min_value=date(1900, 1, 1),
        max_value=db.now().date(),
        format="DD/MM/YYYY",
        key=key("dob"),
    )

    c4, c5, c6 = st.columns(3)
    phone = c4.text_input("Mobile number *", max_chars=10, placeholder="10-digit number", key=key("phone"))
    email = c5.text_input("Email", key=key("email"))
    blood_group = c6.selectbox("Blood group", config.BLOOD_GROUPS, key=key("blood"))
    address = st.text_area("Address", height=80, key=key("address"))

    st.markdown("##### 🩺 Visit details")
    c7, c8, c9 = st.columns(3)
    department = c7.selectbox("Department *", config.DEPARTMENTS, key=key("dept"))
    doctor = c8.text_input("Consulting doctor", key=key("doctor"))
    visit_type = c9.selectbox("Visit type *", config.VISIT_TYPES, key=key("visit"))
    symptoms = st.text_area("Symptoms / reason for visit", height=80, key=key("symptoms"))

    st.markdown("##### 📞 Emergency contact")
    c10, c11 = st.columns(2)
    emergency_name = c10.text_input("Contact name", key=key("em_name"))
    emergency_phone = c11.text_input("Contact number", max_chars=10, key=key("em_phone"))

    return {
        "full_name": full_name.strip(),
        "gender": gender,
        "dob": dob.isoformat() if dob else "",
        "phone": phone.strip(),
        "email": email.strip(),
        "address": address.strip(),
        "blood_group": blood_group,
        "department": department,
        "doctor": doctor.strip(),
        "visit_type": visit_type,
        "symptoms": symptoms.strip(),
        "emergency_name": emergency_name.strip(),
        "emergency_phone": emergency_phone.strip(),
    }


def slip_text(p: dict) -> str:
    """Plain-text registration slip for download / printing."""
    rows = [
        ("Patient ID", p["patient_id"]),
        ("Name", p["full_name"]),
        ("Gender / Age", f"{p['gender']} / {db.calculate_age(p['dob'])} yrs"),
        ("Date of birth", format_date(p["dob"])),
        ("Mobile", p["phone"]),
        ("Blood group", p["blood_group"]),
        ("Department", p["department"]),
        ("Doctor", p["doctor"] or "-"),
        ("Visit type", p["visit_type"]),
        ("Reason", p["symptoms"] or "-"),
        ("Emergency contact", f"{p['emergency_name'] or '-'} {p['emergency_phone']}".strip()),
        ("Registered on", format_datetime(p["registered_at"])),
    ]
    width = 44
    lines = [config.HOSPITAL_NAME.upper().center(width), "PATIENT REGISTRATION SLIP".center(width), "-" * width]
    lines += [f"{label:<18}: {value}" for label, value in rows]
    lines += ["-" * width, "Please keep this slip for your next visit."]
    return "\n".join(lines)


def show_patient_card(p: dict) -> None:
    with st.container(border=True):
        st.markdown(f"#### 🧾 {p['full_name']}  ·  `{p['patient_id']}`")
        c1, c2, c3 = st.columns(3)
        c1.markdown(
            f"**Gender:** {p['gender']}  \n"
            f"**Age:** {db.calculate_age(p['dob'])} yrs  \n"
            f"**DOB:** {format_date(p['dob'])}  \n"
            f"**Blood group:** {p['blood_group']}"
        )
        c2.markdown(
            f"**Mobile:** {p['phone']}  \n"
            f"**Email:** {p['email'] or '-'}  \n"
            f"**Address:** {p['address'] or '-'}  \n"
            f"**Emergency:** {p['emergency_name'] or '-'} {p['emergency_phone']}"
        )
        c3.markdown(
            f"**Department:** {p['department']}  \n"
            f"**Doctor:** {p['doctor'] or '-'}  \n"
            f"**Visit type:** {p['visit_type']}  \n"
            f"**Registered:** {format_datetime(p['registered_at'])}"
        )
        if p["symptoms"]:
            st.markdown(f"**Reason for visit:** {p['symptoms']}")
        st.download_button(
            "⬇️ Download registration slip",
            data=slip_text(p),
            file_name=f"{p['patient_id']}_slip.txt",
            mime="text/plain",
            key=f"slip_{p['patient_id']}",
        )


def count_chart(title: str, counts: pd.Series, axis_label: str) -> None:
    """Bar chart of patient counts with a small heading."""
    st.markdown(f"**{title}**")
    counts = counts.copy()
    counts.index = counts.index.astype(str)
    st.bar_chart(counts.rename_axis(axis_label).rename("Patients"))


# ==================================================================== tabs
def registration_tab():
    st.subheader("New Patient Registration")
    st.caption("Fields marked * are required.")
    st.session_state.setdefault("form_version", 0)

    last = st.session_state.get("last_registered")
    if last:
        st.success(f"✅ Patient registered successfully. Patient ID: **{last['patient_id']}**")
        show_patient_card(last)
        st.divider()

    with st.form("register_form"):
        data = registration_form_fields(key_prefix=f"reg{st.session_state.form_version}")
        submitted = st.form_submit_button("Register patient", type="primary")

    if submitted:
        errors = validate(data)
        if errors:
            for error in errors:
                st.error(error)
        else:
            patient_id = db.add_patient(data)
            st.session_state.last_registered = db.get_patient(patient_id)
            st.session_state.form_version += 1  # gives the form fresh, empty inputs
            st.rerun()


def analytics_tab():
    st.subheader("Patient Analytics")
    df = db.get_all_patients()
    if df.empty:
        st.info("No patients registered yet. Analytics will appear here after the first registration.")
        return

    registered = pd.to_datetime(df["registered_at"])
    today = pd.Timestamp(db.now().date())

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total patients", len(df))
    m2.metric("Registered today", int((registered.dt.normalize() == today).sum()))
    m3.metric("This month", int(((registered.dt.year == today.year) & (registered.dt.month == today.month)).sum()))
    m4.metric("Emergency cases", int((df["visit_type"] == "Emergency").sum()))

    # Daily registrations for the last 30 days (days with no patients show 0)
    last_30_days = pd.date_range(end=today, periods=30, freq="D")
    daily = registered.dt.normalize().value_counts().reindex(last_30_days, fill_value=0)
    st.markdown("**Daily registrations (last 30 days)**")
    st.bar_chart(daily.rename_axis("Date").rename("Patients"))

    c1, c2 = st.columns(2)
    with c1:
        count_chart("Patients by department", df["department"].value_counts(), "Department")
    with c2:
        count_chart("Patients by visit type", df["visit_type"].value_counts(), "Visit type")

    age_groups = pd.cut(
        df["age"].astype(float),
        bins=[-1, 12, 17, 35, 60, 150],
        labels=["0-12", "13-17", "18-35", "36-60", "60+"],
    )
    c3, c4, c5 = st.columns(3)
    with c3:
        count_chart("Gender", df["gender"].value_counts(), "Gender")
    with c4:
        count_chart("Age group (years)", age_groups.value_counts().sort_index(), "Age group")
    with c5:
        count_chart("Blood group", df["blood_group"].value_counts(), "Blood group")

    st.markdown("**Registered patients**")
    st.dataframe(df[TABLE_COLUMNS].rename(columns=COLUMN_LABELS), hide_index=True)
    st.download_button(
        "⬇️ Download all records (CSV)",
        data=df[list(COLUMN_LABELS)].rename(columns=COLUMN_LABELS).to_csv(index=False).encode("utf-8"),
        file_name=f"patients_{today:%Y%m%d}.csv",
        mime="text/csv",
    )


# ==================================================================== main
if not check_login():
    st.stop()

head_left, head_right = st.columns([4, 1])
with head_left:
    st.title(f"🏥 {config.HOSPITAL_NAME}")
    st.caption("Patient Registration Portal")
with head_right:
    st.caption(f"🕒 {db.now():%d %b %Y, %I:%M %p}")
    if get_app_password() and st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

tab_register, tab_analytics = st.tabs(["📝 Patient Registration", "📊 Analytics"])
with tab_register:
    registration_tab()
with tab_analytics:
    analytics_tab()
