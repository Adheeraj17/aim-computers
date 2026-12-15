"""Flask web application and REST API for AIM COMPUTERS."""

from __future__ import annotations

import os
import re
from datetime import datetime

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS
from mysql.connector import Error as MySQLError

from db import (
    DEFAULT_COURSES,
    ensure_database_initialized,
    format_mysql_error,
    get_cursor,
    get_db_settings,
)

load_dotenv()

app = Flask(__name__)
CORS(app)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[0-9+\-\s()]{7,20}$")


def _clean_text(value: object) -> str:
    return str(value or "").strip()


def _serialize_records(rows: list[dict]) -> list[dict]:
    serialized: list[dict] = []
    for row in rows:
        item = dict(row)
        for key, val in item.items():
            if isinstance(val, datetime):
                item[key] = val.strftime("%Y-%m-%d %H:%M:%S")
        serialized.append(item)
    return serialized


def _generate_registration_no(cursor) -> str:
    year = datetime.now().year
    cursor.execute("SELECT COALESCE(MAX(id), 0) + 1 AS next_id FROM registrations")
    row = cursor.fetchone()
    next_id = int(row["next_id"]) if row else 1
    return f"AIM-{year}-{next_id:04d}"


@app.route("/")
def index():
    """Serve the AIM COMPUTERS main website."""
    return render_template("index.html")


@app.route("/api/health", methods=["GET"])
def health():
    """Report Flask and MySQL Workbench database readiness."""
    ok, message = ensure_database_initialized()
    cfg = get_db_settings()
    stats = {"registrations": 0, "contact_messages": 0, "courses": len(DEFAULT_COURSES)}

    if ok:
        try:
            with get_cursor() as (_, cursor):
                cursor.execute("SELECT COUNT(*) AS cnt FROM registrations")
                stats["registrations"] = int(cursor.fetchone()["cnt"])
                cursor.execute("SELECT COUNT(*) AS cnt FROM contact_messages")
                stats["contact_messages"] = int(cursor.fetchone()["cnt"])
                cursor.execute("SELECT COUNT(*) AS cnt FROM courses")
                stats["courses"] = int(cursor.fetchone()["cnt"])
        except MySQLError as exc:
            ok = False
            message = format_mysql_error(exc)

    return jsonify(
        {
            "status": "ok" if ok else "db_unavailable",
            "db_connected": ok,
            "message": message,
            "database": cfg["database"],
            "host": cfg["host"],
            "port": cfg["port"],
            "stats": stats,
        }
    )


@app.route("/api/courses", methods=["GET"])
def list_courses():
    """Return all institute courses from MySQL, or default catalog if DB offline."""
    try:
        ensure_database_initialized()
        with get_cursor() as (_, cursor):
            cursor.execute(
                "SELECT id, code, title, category, duration, level, fee_inr, description, topics "
                "FROM courses ORDER BY id ASC"
            )
            courses = cursor.fetchall()
        return jsonify({"source": "mysql", "courses": courses})
    except MySQLError:
        fallback = [
            {"id": idx + 1, **course} for idx, course in enumerate(DEFAULT_COURSES)
        ]
        return jsonify({"source": "fallback", "courses": fallback})


@app.route("/api/register", methods=["POST"])
def register_student():
    """Validate and save a student course registration into MySQL."""
    payload = request.get_json(silent=True) or {}

    full_name = _clean_text(payload.get("full_name"))
    email = _clean_text(payload.get("email"))
    phone = _clean_text(payload.get("phone"))
    course_name = _clean_text(payload.get("course_name"))
    batch_timing = _clean_text(payload.get("batch_timing"))
    qualification = _clean_text(payload.get("education_qualification"))
    gender = _clean_text(payload.get("gender"))
    address = _clean_text(payload.get("address"))
    notes = _clean_text(payload.get("notes"))

    errors: list[str] = []
    if len(full_name) < 2:
        errors.append("Full name must be at least 2 characters.")
    if not EMAIL_RE.match(email):
        errors.append("Please enter a valid email address.")
    if not PHONE_RE.match(phone):
        errors.append("Please enter a valid phone number.")
    if not course_name:
        errors.append("Please select a course.")
    if not batch_timing:
        errors.append("Please choose a preferred batch timing.")

    if errors:
        return jsonify({"success": False, "error": " ".join(errors)}), 400

    ok, db_msg = ensure_database_initialized()
    if not ok:
        return jsonify({"success": False, "error": db_msg}), 503

    try:
        with get_cursor() as (_, cursor):
            reg_no = _generate_registration_no(cursor)
            cursor.execute(
                """
                INSERT INTO registrations (
                  registration_no, full_name, email, phone, course_name,
                  batch_timing, education_qualification, gender, address, notes, status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Registered')
                """,
                (
                    reg_no,
                    full_name,
                    email,
                    phone,
                    course_name,
                    batch_timing,
                    qualification,
                    gender,
                    address,
                    notes,
                ),
            )
            new_id = cursor.lastrowid
            cursor.execute("SELECT * FROM registrations WHERE id = %s", (new_id,))
            saved = _serialize_records([cursor.fetchone()])[0]

        return (
            jsonify(
                {
                    "success": True,
                    "message": "Registration saved to MySQL database (aim_computers_db.registrations).",
                    "registration": saved,
                }
            ),
            201,
        )
    except MySQLError as exc:
        return jsonify({"success": False, "error": format_mysql_error(exc)}), 503


@app.route("/api/registrations", methods=["GET"])
def get_registrations():
    """Fetch student registrations stored in MySQL."""
    ok, db_msg = ensure_database_initialized()
    if not ok:
        return jsonify({"success": False, "error": db_msg, "registrations": []}), 503

    try:
        with get_cursor() as (_, cursor):
            cursor.execute(
                """
                SELECT id, registration_no, full_name, email, phone, course_name,
                       batch_timing, education_qualification, gender, address,
                       notes, status, registered_at
                FROM registrations
                ORDER BY id DESC
                LIMIT 100
                """
            )
            rows = _serialize_records(cursor.fetchall())
        return jsonify({"success": True, "registrations": rows})
    except MySQLError as exc:
        return (
            jsonify(
                {"success": False, "error": format_mysql_error(exc), "registrations": []}
            ),
            503,
        )


@app.route("/api/contact", methods=["POST"])
def submit_contact():
    """Validate and save a contact inquiry into MySQL."""
    payload = request.get_json(silent=True) or {}

    name = _clean_text(payload.get("name"))
    email = _clean_text(payload.get("email"))
    phone = _clean_text(payload.get("phone"))
    subject = _clean_text(payload.get("subject"))
    message = _clean_text(payload.get("message"))

    errors: list[str] = []
    if len(name) < 2:
        errors.append("Name must be at least 2 characters.")
    if not EMAIL_RE.match(email):
        errors.append("Please enter a valid email address.")
    if phone and not PHONE_RE.match(phone):
        errors.append("Please enter a valid phone number.")
    if len(subject) < 2:
        errors.append("Subject is required.")
    if len(message) < 5:
        errors.append("Message must be at least 5 characters.")

    if errors:
        return jsonify({"success": False, "error": " ".join(errors)}), 400

    ok, db_msg = ensure_database_initialized()
    if not ok:
        return jsonify({"success": False, "error": db_msg}), 503

    try:
        with get_cursor() as (_, cursor):
            cursor.execute(
                """
                INSERT INTO contact_messages (name, email, phone, subject, message)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (name, email, phone, subject, message),
            )
            new_id = cursor.lastrowid
            cursor.execute("SELECT * FROM contact_messages WHERE id = %s", (new_id,))
            saved = _serialize_records([cursor.fetchone()])[0]

        return (
            jsonify(
                {
                    "success": True,
                    "message": "Your message has been saved in MySQL (aim_computers_db.contact_messages).",
                    "contact": saved,
                }
            ),
            201,
        )
    except MySQLError as exc:
        return jsonify({"success": False, "error": format_mysql_error(exc)}), 503


@app.route("/api/contacts", methods=["GET"])
def get_contacts():
    """Fetch recent contact inquiries stored in MySQL."""
    ok, db_msg = ensure_database_initialized()
    if not ok:
        return jsonify({"success": False, "error": db_msg, "contacts": []}), 503

    try:
        with get_cursor() as (_, cursor):
            cursor.execute(
                """
                SELECT id, name, email, phone, subject, message, created_at
                FROM contact_messages
                ORDER BY id DESC
                LIMIT 50
                """
            )
            rows = _serialize_records(cursor.fetchall())
        return jsonify({"success": True, "contacts": rows})
    except MySQLError as exc:
        return (
            jsonify({"success": False, "error": format_mysql_error(exc), "contacts": []}),
            503,
        )


if __name__ == "__main__":
    ensure_database_initialized()
    is_cloud = bool(os.getenv("PORT"))
    host = os.getenv("FLASK_HOST", "0.0.0.0" if is_cloud else "127.0.0.1")
    port = int(os.getenv("PORT", os.getenv("FLASK_PORT", "5050")))
    debug = os.getenv("FLASK_DEBUG", "false" if is_cloud else "true").lower() == "true"
    app.run(host=host, port=port, debug=debug)
