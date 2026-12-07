# 🏥 Hospital Name – Patient Registration Portal

A simple web portal for registering hospital patients, built with **Python + Streamlit + SQLite**.

## Features

The app has two tabs:

**📝 Patient Registration**
- Form for personal details, visit details and emergency contact
- Checks the entries (required fields, 10-digit mobile number, valid email)
- Automatic Patient ID, e.g. `PAT-2026-00001`
- Shows a registration card with a downloadable slip

**📊 Analytics**
- Total patients, registered today, this month, emergency cases
- Daily registrations for the last 30 days
- Charts by department, visit type, gender, age group and blood group
- Table of registered patients with **Download all records (CSV)**

Optional: a staff password (see below).

## Project structure

```
hospital-patient-portal/
├── app.py                 # Streamlit user interface (main file)
├── database.py            # SQLite database functions
├── config.py              # Hospital name, departments, dropdown options
├── requirements.txt       # Python packages
├── .gitignore             # Files Git should not upload
├── .streamlit/
│   └── config.toml        # Theme colours
└── README.md
```

The database file `data/patients.db` is created automatically the first time the app runs.
To change the hospital name, edit `HOSPITAL_NAME` in `config.py`.

---

## 1. Run on your computer

Requires Python 3.9 or newer.

```bash
cd hospital-patient-portal

# (optional) create a virtual environment
python -m venv .venv
# Windows:      .venv\Scripts\activate
# Mac / Linux:  source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

The app opens in your browser at http://localhost:8501.

---

## 2. Upload to GitHub

### Option A – Using the GitHub website (no Git needed)

1. Sign in at https://github.com and click **New repository**.
2. Name it `hospital-patient-portal`, choose **Public**, and click **Create repository**.
3. Click **uploading an existing file**.
4. Drag in all files from the folder: `app.py`, `database.py`, `config.py`, `requirements.txt`, `README.md`, and the `.streamlit` folder.
   *(On Mac, press `Cmd + Shift + .` in Finder to show hidden files like `.streamlit` and `.gitignore`. They are optional — the app works without them.)*
5. Click **Commit changes**.

### Option B – Using Git commands

```bash
cd hospital-patient-portal
git init
git add .
git commit -m "Hospital patient registration portal"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/hospital-patient-portal.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

---

## 3. Deploy free on Streamlit Community Cloud

1. Go to https://share.streamlit.io and sign in with your GitHub account.
2. Click **Create app** → **Deploy a public app from GitHub**.
3. Fill in:
   - **Repository:** `YOUR-USERNAME/hospital-patient-portal`
   - **Branch:** `main`
   - **Main file path:** `app.py`
4. Click **Deploy**. After a minute or two you get a public link like
   `https://hospital-patient-portal.streamlit.app`.

Every time you push changes to GitHub, the app updates automatically.

### Turn on the staff password (recommended)

In Streamlit Cloud open your app → **Settings** → **Secrets**, paste the line below, and save:

```toml
APP_PASSWORD = "choose-a-strong-password"
```

To use a password when running locally, create the file `.streamlit/secrets.toml` with the same line.
(It is listed in `.gitignore`, so it is never uploaded to GitHub.)

---

## Important notes

- **Data on Streamlit Cloud is temporary.** The SQLite file is stored on the app's server and is
  erased when the app restarts, sleeps or is redeployed. Download your records regularly from the
  Analytics tab, or connect a hosted database (for example PostgreSQL on Supabase or Neon) for
  permanent storage.
- This is a learning / demo project. Do not store real patient information on a public app
  without a password, a permanent secure database, and your hospital's data-protection approval.
