"""MySQL database helpers for AIM COMPUTERS."""

from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Any, Iterator
from urllib.parse import parse_qs, unquote, urlparse

from dotenv import load_dotenv
import mysql.connector
from mysql.connector import Error as MySQLError

DEFAULT_COURSES: list[dict[str, Any]] = [
    {
        "code": "MS-OFFICE",
        "title": "MS - Office",
        "category": "Office & Accounting",
        "duration": "2 Months",
        "level": "Beginner",
        "fee_inr": 3500,
        "description": (
            "Complete office productivity mastery for students, job seekers, "
            "and administrative professionals."
        ),
        "topics": "MS Word, MS Excel (Formulas & Charts), MS PowerPoint, MS Access, Internet & Email",
    },
    {
        "code": "PHOTOSHOP",
        "title": "Photoshop",
        "category": "Design & Web",
        "duration": "2 Months",
        "level": "Beginner to Intermediate",
        "fee_inr": 4500,
        "description": (
            "Creative photo editing, retouching, color correction, and social media/"
            "print graphics using Adobe Photoshop."
        ),
        "topics": "Layers & Masks, Photo Retouching, Color Grading, Poster & Banner Design, Typography",
    },
    {
        "code": "TALLY",
        "title": "Tally",
        "category": "Office & Accounting",
        "duration": "3 Months",
        "level": "Beginner to Professional",
        "fee_inr": 5000,
        "description": (
            "Practical computerized accounting, inventory management, and taxation "
            "with TallyPrime & GST."
        ),
        "topics": "Company Creation, Ledgers & Vouchers, Inventory, GST Billing & Returns, TDS & Payroll",
    },
    {
        "code": "DTP",
        "title": "DTP",
        "category": "Design & Web",
        "duration": "3 Months",
        "level": "Beginner to Intermediate",
        "fee_inr": 5000,
        "description": (
            "Desktop Publishing training for print media, brochures, wedding cards, "
            "books, and commercial layouts."
        ),
        "topics": "Adobe PageMaker, CorelDRAW, Adobe Photoshop, Print Pre-press, Flex & Brochure Design",
    },
    {
        "code": "WEB-DESIGN",
        "title": "Web Designing",
        "category": "Design & Web",
        "duration": "3 Months",
        "level": "Beginner to Intermediate",
        "fee_inr": 6500,
        "description": (
            "Build responsive, modern websites from scratch with clean layouts, "
            "styling, and interactive scripts."
        ),
        "topics": "HTML5 Semantic Markup, CSS3 & Flexbox/Grid, JavaScript Basics, Responsive Design, Hosting",
    },
    {
        "code": "DCA-PGDCA",
        "title": "DCA / PGDCA",
        "category": "Diploma",
        "duration": "6 / 12 Months",
        "level": "Comprehensive Diploma",
        "fee_inr": 12000,
        "description": (
            "Career-ready Diploma and Post Graduate Diploma covering computer "
            "fundamentals, office tools, programming, and databases."
        ),
        "topics": "Computer Fundamentals, MS Office, Tally, Web Designing, C Programming, DBMS & Project",
    },
    {
        "code": "C-LANG",
        "title": "C",
        "category": "Programming & DB",
        "duration": "2 Months",
        "level": "Foundation",
        "fee_inr": 4000,
        "description": (
            "Build rock-solid programming logic with procedural C programming "
            "and memory fundamentals."
        ),
        "topics": "Variables & Control Flow, Functions & Recursion, Arrays & Strings, Pointers, Structures & Files",
    },
    {
        "code": "CPP-LANG",
        "title": "C++",
        "category": "Programming & DB",
        "duration": "2 Months",
        "level": "Intermediate",
        "fee_inr": 4500,
        "description": (
            "Master Object-Oriented Programming (OOP) and core software design "
            "principles using C++."
        ),
        "topics": "Classes & Objects, Constructors, Inheritance & Polymorphism, Operator Overloading, Templates & STL",
    },
    {
        "code": "JAVA",
        "title": "JAVA",
        "category": "Programming & DB",
        "duration": "3 Months",
        "level": "Intermediate",
        "fee_inr": 6500,
        "description": (
            "Industry-standard Java development covering Core Java, OOP, exception "
            "handling, and database connectivity."
        ),
        "topics": "Core Java & JVM, OOP Principles, Packages & Interfaces, Collections Framework, Exception Handling & JDBC",
    },
    {
        "code": "PYTHON",
        "title": "Python",
        "category": "Programming & DB",
        "duration": "3 Months",
        "level": "Beginner to Intermediate",
        "fee_inr": 6500,
        "description": (
            "Learn versatile Python programming for scripting, automation, data "
            "handling, and backend web foundations."
        ),
        "topics": "Python Syntax & Data Types, Functions & Modules, File Handling, OOP in Python, Database & Project",
    },
    {
        "code": "DATA-STRUCT",
        "title": "Data Structures",
        "category": "Programming & DB",
        "duration": "3 Months",
        "level": "Intermediate to Advanced",
        "fee_inr": 6000,
        "description": (
            "Strengthen problem-solving and technical interview readiness with "
            "core data structures and algorithms."
        ),
        "topics": "Complexity Analysis, Arrays & Linked Lists, Stacks & Queues, Trees & Graphs, Searching & Sorting",
    },
    {
        "code": "ORACLE-DBMS",
        "title": "ORACLE (DBMS)",
        "category": "Programming & DB",
        "duration": "3 Months",
        "level": "Intermediate",
        "fee_inr": 6000,
        "description": (
            "Design and query enterprise relational databases using Oracle "
            "Database, SQL, and PL/SQL."
        ),
        "topics": "RDBMS & ER Modeling, Normalization, SQL Queries & Joins, Views & Indexes, PL/SQL Procedures & Triggers",
    },
]


def get_db_settings() -> dict[str, Any]:
    """Read MySQL connection configuration from .env or cloud environment variables."""
    if not os.getenv("PORT"):
        load_dotenv(override=True)

    ssl_ca = os.getenv("MYSQL_SSL_CA", "")
    mysql_url = os.getenv("MYSQL_URL") or os.getenv("MYSQL_PUBLIC_URL") or ""
    if mysql_url:
        parsed = urlparse(mysql_url)
        query = {k.lower(): [v.lower() for v in vals] for k, vals in parse_qs(parsed.query).items()}
        ssl_mode = (query.get("ssl-mode") or query.get("sslmode") or [""])[0]
        host = parsed.hostname or "127.0.0.1"
        ssl_required = (
            ssl_mode in ("required", "verify_ca", "verify_identity")
            or os.getenv("MYSQL_SSL_REQUIRED", "").lower() == "true"
            or "aivencloud.com" in host
        )
        return {
            "host": host,
            "port": parsed.port or 3306,
            "user": unquote(parsed.username or "root"),
            "password": unquote(parsed.password or ""),
            "database": (parsed.path or "/aim_computers_db").lstrip("/") or "aim_computers_db",
            "ssl": ssl_required,
            "ssl_ca": ssl_ca,
        }

    host = os.getenv("MYSQL_HOST") or os.getenv("MYSQLHOST") or "127.0.0.1"
    ssl_required = (
        os.getenv("MYSQL_SSL_REQUIRED", "").lower() == "true"
        or "aivencloud.com" in host
    )
    return {
        "host": host,
        "port": int(os.getenv("MYSQL_PORT") or os.getenv("MYSQLPORT") or "3306"),
        "user": os.getenv("MYSQL_USER") or os.getenv("MYSQLUSER") or "root",
        "password": os.getenv("MYSQL_PASSWORD") or os.getenv("MYSQLPASSWORD") or "",
        "database": (
            os.getenv("MYSQL_DATABASE")
            or os.getenv("MYSQLDATABASE")
            or "aim_computers_db"
        ),
        "ssl": ssl_required,
        "ssl_ca": ssl_ca,
    }


def _connect(include_database: bool = True) -> mysql.connector.MySQLConnection:
    cfg = get_db_settings()
    params: dict[str, Any] = {
        "host": cfg["host"],
        "port": cfg["port"],
        "user": cfg["user"],
        "password": cfg["password"],
        "connection_timeout": 5,
    }
    if include_database:
        params["database"] = cfg["database"]
    if cfg.get("ssl"):
        params["ssl_disabled"] = False
        if cfg.get("ssl_ca"):
            params["ssl_ca"] = cfg["ssl_ca"]
            params["ssl_verify_cert"] = True
        else:
            params["ssl_verify_cert"] = False
    return mysql.connector.connect(**params)


@contextmanager
def get_cursor(dictionary: bool = True) -> Iterator[Any]:
    """Yield a MySQL cursor and commit/close cleanly."""
    conn = _connect(include_database=True)
    cursor = conn.cursor(dictionary=dictionary)
    try:
        yield conn, cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()


def ensure_database_initialized() -> tuple[bool, str]:
    """Create database, tables, and default courses if MySQL is reachable."""
    cfg = get_db_settings()
    db_name = cfg["database"]
    try:
        try:
            conn = _connect(include_database=True)
            cursor = conn.cursor()
        except MySQLError as exc:
            if getattr(exc, "errno", None) != 1049:
                raise
            conn = _connect(include_database=False)
            cursor = conn.cursor()
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            cursor.execute(f"USE `{db_name}`")

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS courses (
              id INT AUTO_INCREMENT PRIMARY KEY,
              code VARCHAR(30) NOT NULL UNIQUE,
              title VARCHAR(100) NOT NULL,
              category VARCHAR(60) NOT NULL,
              duration VARCHAR(40) NOT NULL,
              level VARCHAR(40) NOT NULL,
              fee_inr INT NOT NULL DEFAULT 0,
              description TEXT NOT NULL,
              topics TEXT NOT NULL,
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS registrations (
              id INT AUTO_INCREMENT PRIMARY KEY,
              registration_no VARCHAR(24) NOT NULL UNIQUE,
              full_name VARCHAR(120) NOT NULL,
              email VARCHAR(150) NOT NULL,
              phone VARCHAR(20) NOT NULL,
              course_name VARCHAR(100) NOT NULL,
              batch_timing VARCHAR(60) NOT NULL,
              education_qualification VARCHAR(100) DEFAULT '',
              gender VARCHAR(20) DEFAULT '',
              address TEXT,
              notes TEXT,
              status VARCHAR(30) NOT NULL DEFAULT 'Registered',
              registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS contact_messages (
              id INT AUTO_INCREMENT PRIMARY KEY,
              name VARCHAR(120) NOT NULL,
              email VARCHAR(150) NOT NULL,
              phone VARCHAR(20) DEFAULT '',
              subject VARCHAR(150) NOT NULL,
              message TEXT NOT NULL,
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        insert_sql = """
            INSERT INTO courses (code, title, category, duration, level, fee_inr, description, topics)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
              title = VALUES(title),
              category = VALUES(category),
              duration = VALUES(duration),
              level = VALUES(level),
              fee_inr = VALUES(fee_inr),
              description = VALUES(description),
              topics = VALUES(topics)
        """
        rows = [
            (
                c["code"],
                c["title"],
                c["category"],
                c["duration"],
                c["level"],
                c["fee_inr"],
                c["description"],
                c["topics"],
            )
            for c in DEFAULT_COURSES
        ]
        cursor.executemany(insert_sql, rows)
        conn.commit()
        cursor.close()
        conn.close()
        return True, f"Connected to MySQL database `{db_name}` on {cfg['host']}:{cfg['port']}"
    except MySQLError as exc:
        return False, format_mysql_error(exc)


def format_mysql_error(exc: MySQLError) -> str:
    """Return an actionable message for common MySQL connection errors."""
    code = getattr(exc, "errno", None)
    cfg = get_db_settings()
    if code == 1045:
        return (
            f"MySQL authentication failed for user '{cfg['user']}'. "
            "Please update MYSQL_USER / MYSQL_PASSWORD in your .env file to match MySQL Workbench."
        )
    if code in (2002, 2003):
        return (
            f"Cannot connect to MySQL Server at {cfg['host']}:{cfg['port']}. "
            "Please ensure the MySQL service is running."
        )
    return f"MySQL error ({code}): {exc.msg}"
