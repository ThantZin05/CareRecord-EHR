import os
import re
import sqlite3
import secrets
import smtplib
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from functools import wraps
from pathlib import Path

from flask import (
    Flask, abort, flash, g, redirect, render_template, request,
    session, url_for
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
INSTANCE_DIR.mkdir(exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-this-secret-key"),
    DATABASE=str(INSTANCE_DIR / "carerecord.sqlite3"),
    UPLOAD_FOLDER=str(UPLOAD_DIR),
    MAX_CONTENT_LENGTH=5 * 1024 * 1024,
)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(app.config["DATABASE"])
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            is_verified INTEGER NOT NULL DEFAULT 0,
            verify_token TEXT,
            verify_expires TEXT,
            reset_token TEXT,
            reset_expires TEXT,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doctor_id INTEGER NOT NULL,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            date_of_birth TEXT NOT NULL,
            gender TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            blood_type TEXT,
            weight REAL,
            height REAL,
            allergies TEXT,
            medications TEXT,
            medical_history TEXT,
            immunization_status INTEGER NOT NULL DEFAULT 0,
            smoking_status TEXT NOT NULL DEFAULT 'Not specified',
            last_visit TEXT,
            image_filename TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
        );
    """)
    
    # Add doctor profile columns to existing databases.
    doctor_columns = {
        row[1]
        for row in db.execute(
            "PRAGMA table_info(doctors)"
        ).fetchall()
    }

    profile_columns = {
        "phone": "TEXT",
        "specialization": "TEXT",
        "department": "TEXT",
    }

    for column, column_type in profile_columns.items():
        if column not in doctor_columns:
            db.execute(
                f"ALTER TABLE doctors ADD COLUMN {column} {column_type}"
            )
            
    # A verified sample account makes the Monday demonstration reliable.
    demo = db.execute("SELECT id FROM doctors WHERE username = ?", ("demo",)).fetchone()
    if demo is None:
        db.execute(
            """INSERT INTO doctors
               (full_name, username, email, password_hash, is_verified, created_at)
               VALUES (?, ?, ?, ?, 1, ?)""",
            (
                "Dr. Demo User", "demo", "demo@carerecord.local",
                generate_password_hash("DemoDoctor123!"), datetime.now(timezone.utc).isoformat()
            ),
        )
    db.commit()
    db.close()


def utc_now():
    return datetime.now(timezone.utc)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "doctor_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def send_email_or_show_link(to_email, subject, body, dev_link):
    """Send SMTP mail when configured; otherwise expose a local demo link."""
    host = os.environ.get("MAIL_SERVER")
    username = os.environ.get("MAIL_USERNAME")
    password = os.environ.get("MAIL_PASSWORD")
    sender = os.environ.get("MAIL_DEFAULT_SENDER", username or "noreply@carerecord.local")
    if host and username and password:
        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = sender
        message["To"] = to_email
        message.set_content(body)
        port = int(os.environ.get("MAIL_PORT", "587"))
        with smtplib.SMTP(host, port, timeout=15) as smtp:
            smtp.starttls()
            smtp.login(username, password)
            smtp.send_message(message)
        flash("Email sent. Please check your inbox.", "success")
    else:
        flash("Email is not configured in this demo. Use this local link: " + dev_link, "info")


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_patient_image(file_storage, existing_filename=None):
    if not file_storage or not file_storage.filename:
        return existing_filename
    if not allowed_file(file_storage.filename):
        raise ValueError("Please upload a PNG, JPG, JPEG, GIF or WEBP image.")
    original = secure_filename(file_storage.filename)
    extension = original.rsplit(".", 1)[1].lower()
    filename = f"{secrets.token_hex(12)}.{extension}"
    file_storage.save(str(UPLOAD_DIR / filename))
    return filename


def get_patient_for_doctor(patient_id):
    patient = get_db().execute(
        "SELECT * FROM patients WHERE id = ? AND doctor_id = ?",
        (patient_id, session["doctor_id"]),
    ).fetchone()
    if patient is None:
        abort(404)
    return patient


def patient_form_values():
    form = request.form
    required = ["first_name", "last_name", "date_of_birth", "gender"]
    if any(not form.get(field, "").strip() for field in required):
        raise ValueError("Please complete first name, last name, date of birth and gender.")
    weight_text = form.get("weight", "").strip()
    height_text = form.get("height", "").strip()
    try:
        weight = float(weight_text) if weight_text else None
        height = float(height_text) if height_text else None
    except ValueError:
        raise ValueError("Weight and height must be numbers.")
    return {
        "first_name": form["first_name"].strip(),
        "last_name": form["last_name"].strip(),
        "date_of_birth": form["date_of_birth"],
        "gender": form["gender"],
        "phone": form.get("phone", "").strip(),
        "email": form.get("email", "").strip(),
        "blood_type": form.get("blood_type", ""),
        "weight": weight,
        "height": height,
        "allergies": form.get("allergies", "").strip(),
        "medications": form.get("medications", "").strip(),
        "medical_history": form.get("medical_history", "").strip(),
        "immunization_status": 1 if form.get("immunization_status") == "on" else 0,
        "smoking_status": form.get("smoking_status", "Not specified"),
        "last_visit": form.get("last_visit", "").strip(),
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    db = get_db()

    # Retrieve the currently logged-in doctor's information.
    doctor = db.execute(
        "SELECT * FROM doctors WHERE id = ?",
        (session["doctor_id"],)
    ).fetchone()

    if doctor is None:
        session.clear()
        flash("Doctor account not found. Please log in again.", "warning")
        return redirect(url_for("login"))

    # Save profile changes when the form is submitted.
    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        phone = request.form.get("phone", "").strip()
        specialization = request.form.get("specialization", "").strip()
        department = request.form.get("department", "").strip()

        if not full_name:
            flash("Full name is required.", "danger")

        else:
            db.execute(
                """
                UPDATE doctors
                SET full_name = ?,
                    phone = ?,
                    specialization = ?,
                    department = ?
                WHERE id = ?
                """,
                (
                    full_name,
                    phone,
                    specialization,
                    department,
                    session["doctor_id"]
                )
            )

            db.commit()

            # Update the name displayed in the navigation bar.
            session["doctor_name"] = full_name

            flash("Your profile has been updated.", "success")

            return redirect(url_for("profile"))

    # Retrieve the latest profile information.
    doctor = db.execute(
        "SELECT * FROM doctors WHERE id = ?",
        (session["doctor_id"],)
    ).fetchone()

    return render_template(
        "profile.html",
        doctor=doctor
    )

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not full_name or not username or not email or not password:
            flash("Please complete every field.", "danger")
            return render_template("register.html")
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Please enter a valid email address.", "danger")
            return render_template("register.html")
        if len(password) < 10 or not re.search(r"[A-Z]", password) or not re.search(r"[a-z]", password) or not re.search(r"\d", password):
            flash("Use at least 10 characters with uppercase, lowercase and a number.", "danger")
            return render_template("register.html")
        token = secrets.token_urlsafe(32)
        expires = (utc_now() + timedelta(hours=24)).isoformat()
        db = get_db()
        try:
            cursor = db.execute(
                """INSERT INTO doctors
                   (full_name, username, email, password_hash, is_verified, verify_token, verify_expires, created_at)
                   VALUES (?, ?, ?, ?, 0, ?, ?, ?)""",
                (full_name, username, email, generate_password_hash(password), token, expires, utc_now().isoformat()),
            )
            doctor_id = cursor.lastrowid
            db.commit()
        except sqlite3.IntegrityError:
            flash("That username or email is already registered.", "danger")
            return render_template("register.html")
        verify_link = url_for("verify_email", token=token, _external=True)
        send_email_or_show_link(email, "Verify your CareRecord account", f"Hello {full_name},\n\nVerify your account: {verify_link}\n\nThis link expires in 24 hours.", verify_link)
        return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/verify/<token>")
def verify_email(token):
    db = get_db()
    doctor = db.execute("SELECT * FROM doctors WHERE verify_token = ?", (token,)).fetchone()
    if doctor is None:
        flash("That verification link is invalid or has already been used.", "danger")
    elif not doctor["verify_expires"] or datetime.fromisoformat(doctor["verify_expires"]) < utc_now():
        flash("That verification link has expired. Please register again or contact the administrator.", "warning")
    else:
        db.execute("UPDATE doctors SET is_verified = 1, verify_token = NULL, verify_expires = NULL WHERE id = ?", (doctor["id"],))
        db.commit()
        flash("Your email is verified. You can now log in.", "success")
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("doctor_id"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        login_name = request.form.get("login_name", "").strip()
        password = request.form.get("password", "")
        doctor = get_db().execute(
            "SELECT * FROM doctors WHERE username = ? OR email = ?",
            (login_name, login_name.lower()),
        ).fetchone()
        if doctor and check_password_hash(doctor["password_hash"], password):
            if not doctor["is_verified"]:
                flash("Please verify your email before logging in.", "warning")
            else:
                session.clear()
                session["doctor_id"] = doctor["id"]
                session["doctor_name"] = doctor["full_name"]
                flash("Welcome back, " + doctor["full_name"] + ".", "success")
                return redirect(url_for("dashboard"))
        else:
            flash("Incorrect username/email or password.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))


@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        doctor = get_db().execute("SELECT * FROM doctors WHERE email = ?", (email,)).fetchone()
        # Same public response whether or not the address exists.
        if doctor:
            token = secrets.token_urlsafe(32)
            expires = (utc_now() + timedelta(hours=1)).isoformat()
            db = get_db()
            db.execute("UPDATE doctors SET reset_token = ?, reset_expires = ? WHERE id = ?", (token, expires, doctor["id"]))
            db.commit()
            reset_link = url_for("reset_password", token=token, _external=True)
            send_email_or_show_link(email, "Reset your CareRecord password", f"Reset your password: {reset_link}\n\nThis link expires in one hour.", reset_link)
        else:
            flash("If an account exists for that email, reset instructions have been generated.", "info")
        return redirect(url_for("login"))
    return render_template("forgot_password.html")


@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    doctor = get_db().execute("SELECT * FROM doctors WHERE reset_token = ?", (token,)).fetchone()
    if doctor is None or not doctor["reset_expires"] or datetime.fromisoformat(doctor["reset_expires"]) < utc_now():
        flash("This password reset link is invalid or expired.", "danger")
        return redirect(url_for("forgot_password"))
    if request.method == "POST":
        password = request.form.get("password", "")
        if len(password) < 10 or not re.search(r"[A-Z]", password) or not re.search(r"[a-z]", password) or not re.search(r"\d", password):
            flash("Use at least 10 characters with uppercase, lowercase and a number.", "danger")
        elif password != request.form.get("confirm_password", ""):
            flash("The passwords do not match.", "danger")
        else:
            db = get_db()
            db.execute("UPDATE doctors SET password_hash = ?, reset_token = NULL, reset_expires = NULL WHERE id = ?", (generate_password_hash(password), doctor["id"]))
            db.commit()
            flash("Password updated. Please log in.", "success")
            return redirect(url_for("login"))
    return render_template("reset_password.html")


@app.route("/dashboard")
@login_required
def dashboard():
    patients = get_db().execute(
        "SELECT * FROM patients WHERE doctor_id = ? ORDER BY last_name, first_name",
        (session["doctor_id"],),
    ).fetchall()
    return render_template("dashboard.html", patients=patients)


@app.route("/patients/new", methods=["GET", "POST"])
@login_required
def new_patient():
    if request.method == "POST":
        try:
            values = patient_form_values()
            image_filename = save_patient_image(request.files.get("patient_image"))
            now = utc_now().isoformat()
            columns = list(values.keys())
            placeholders = ", ".join(["?"] * (len(columns) + 4))
            sql = f"INSERT INTO patients (doctor_id, {', '.join(columns)}, image_filename, created_at, updated_at) VALUES ({placeholders})"
            get_db().execute(sql, [session["doctor_id"]] + list(values.values()) + [image_filename, now, now])
            get_db().commit()
            flash("Patient record created.", "success")
            return redirect(url_for("dashboard"))
        except ValueError as error:
            flash(str(error), "danger")
    return render_template("patient_form.html", patient=None, page_title="Add patient")


@app.route("/patients/<int:patient_id>")
@login_required
def patient_detail(patient_id):
    patient = get_patient_for_doctor(patient_id)
    return render_template("patient_detail.html", patient=patient)


@app.route("/patients/<int:patient_id>/edit", methods=["GET", "POST"])
@login_required
def edit_patient(patient_id):
    patient = get_patient_for_doctor(patient_id)
    if request.method == "POST":
        try:
            values = patient_form_values()
            image_filename = save_patient_image(request.files.get("patient_image"), patient["image_filename"])
            values["image_filename"] = image_filename
            values["updated_at"] = utc_now().isoformat()
            assignments = ", ".join([f"{key} = ?" for key in values])
            params = list(values.values()) + [patient_id, session["doctor_id"]]
            get_db().execute(f"UPDATE patients SET {assignments} WHERE id = ? AND doctor_id = ?", params)
            get_db().commit()
            flash("Patient record updated.", "success")
            return redirect(url_for("patient_detail", patient_id=patient_id))
        except ValueError as error:
            flash(str(error), "danger")
    return render_template("patient_form.html", patient=patient, page_title="Edit patient")


@app.route("/patients/<int:patient_id>/delete", methods=["POST"])
@login_required
def delete_patient(patient_id):
    patient = get_patient_for_doctor(patient_id)
    image_filename = patient["image_filename"]
    get_db().execute("DELETE FROM patients WHERE id = ? AND doctor_id = ?", (patient_id, session["doctor_id"]))
    get_db().commit()
    if image_filename:
        try:
            (UPLOAD_DIR / image_filename).unlink(missing_ok=True)
        except OSError:
            pass
    flash("Patient record deleted.", "success")
    return redirect(url_for("dashboard"))


@app.errorhandler(413)
def file_too_large(_error):
    flash("Image is too large. Maximum upload size is 5 MB.", "danger")
    return redirect(request.referrer or url_for("dashboard"))


@app.context_processor
def inject_doctor():
    return {"current_doctor": session.get("doctor_name")}


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
