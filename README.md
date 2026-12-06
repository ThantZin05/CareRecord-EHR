# CareRecord — Electronic Health Record Prototype

A small educational EHR web application built with Python, Flask, SQLite, HTML5, CSS3, Bootstrap 5.3 and Flatpickr.

> **Important:** This is a university demonstration prototype, not a clinical product. Use fictional patient data only. It has not been security-audited and is not suitable for real patient information or clinical decisions.

## 1. Features

- Home page with navigation and contextual EHR information.
- Doctor registration with email verification.
- Doctor login with username or email and securely hashed passwords.
- Password reset flow with expiring reset links.
- Doctor dashboard showing only the doctor's own patients.
- Doctor profile management with editable full name, phone number, specialization and department. Username and email are displayed as read-only account information.
- Patient CRUD: create, list, view, update and delete.
- Patient demographics, contact details, blood group, weight, height, allergies, medication, medical history, immunisation checkbox and smoking-status radio buttons.
- Date of birth input and Flatpickr date picker for the last-visit date.
- Patient image upload and display (PNG, JPG, JPEG, GIF, WEBP; maximum 5 MB).
- SQLite database with a foreign key linking each patient to the doctor who created the record.

## 2. Run locally

Requires Python 3.10 or newer.

### Windows PowerShell

```powershell
cd carerecord
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

### macOS / Linux

```bash
cd carerecord
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser. The SQLite database is automatically created at `instance/carerecord.sqlite3` on the first run.

## 3. Demo account

A verified demo doctor is created automatically:

- Username: `demo`
- Password: `DemoDoctor123!`

Use fictional patients during the demo. Create one or two example records before presenting so you can demonstrate viewing, editing and deleting a record.

## 4. Email verification and password reset

The application supports SMTP email delivery when the following environment variables are set:

- `MAIL_SERVER`
- `MAIL_PORT` (usually `587`)
- `MAIL_USERNAME`
- `MAIL_PASSWORD`
- `MAIL_DEFAULT_SENDER`

Without SMTP configuration, the app is in **local development mode**: it displays the verification or password-reset URL in a flash message so the flow can still be demonstrated. Copy the full URL into the browser. This fallback is for local coursework demonstration only; it is not production email delivery.

Example (PowerShell; replace with your mail provider's settings):

```powershell
$env:MAIL_SERVER="smtp.example.com"
$env:MAIL_PORT="587"
$env:MAIL_USERNAME="your-email@example.com"
$env:MAIL_PASSWORD="your-app-password"
$env:MAIL_DEFAULT_SENDER="your-email@example.com"
python app.py
```

## 5. Main routes

| Route | Purpose |
|---|---|
| `/` | Home page |
| `/about` | EHR information and scope |
| `/register` | Doctor registration |
| `/login` | Doctor login |
| `/profile` | View and update the logged-in doctor's profile |
| `/forgot-password` | Request password reset |
| `/dashboard` | Logged-in doctor's patient list |
| `/patients/new` | Create patient record |
| `/patients/<id>` | View patient record |
| `/patients/<id>/edit` | Update patient record |
| `/patients/<id>/delete` | Delete patient record (POST only) |

## 6. Database design

- `doctors`: Stores doctor account information, including full name, username, email, password hash, phone number, specialization, department, email verification 
status and password-reset tokens.

- `patients`: Stores patient demographics and clinical information, including contact details, medical history, medication, allergies and vital information. 
The `doctor_id` field is a foreign key referencing `doctors.id`.

Every patient list, view, update and delete query checks both the patient ID and the logged-in `doctor_id`. This is the basic ownership rule that keeps doctors' 
records separated in this prototype.

## 7. Files

- `app.py` — Flask routes, authentication, database access and CRUD logic.
- `templates/` — HTML pages using Jinja templates and Bootstrap.
- `static/uploads/` — uploaded patient images.
- `instance/` — automatically created SQLite database (not included in source control).

## 8. Limitations and future work

For a real deployment, the application would need HTTPS, CSRF protection, stronger session configuration, role-based access controls, audit logs, secure managed storage, backups, privacy/legal review, validated clinical workflows, and interoperability standards such as HL7 FHIR. The local demo uses a development secret key unless `SECRET_KEY` is configured. Bootstrap and Flatpickr are loaded from CDNs, so internet access is needed for those assets.
