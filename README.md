# AIM COMPUTERS — Institute Website & MySQL Workbench Portal

A full-stack website for **AIM COMPUTERS** featuring the complete course catalog (from your institute banner), student course registration stored in **MySQL (MySQL Workbench)**, a contact inquiry form, and a live database records viewer.

## Features
- **Courses Catalog (12 Courses)**: MS - Office, Photoshop, Tally, DTP, Web Designing, DCA / PGDCA, C, C++, JAVA, Python, Data Structures, and ORACLE (DBMS) with category filters, search, and one-click course pre-fill for registration.
- **Student Registration Form**: Validates input, generates a unique registration number (`AIM-YYYY-XXXX`), and inserts records directly into `aim_computers_db.registrations`.
- **Contact Form**: Stores student/parent inquiries directly into `aim_computers_db.contact_messages`.
- **Live MySQL Records Viewer**: Inspect saved registrations and inquiries directly on the page or inside **MySQL Workbench**.

## Project Structure
- `app.py` — Flask server and REST API (`/api/health`, `/api/courses`, `/api/register`, `/api/registrations`, `/api/contact`, `/api/contacts`)
- `db.py` — MySQL connection helper and automatic schema/course initialization
- `schema.sql` — SQL script you can also open and run in MySQL Workbench
- `templates/index.html` — Website layout (Home, Courses, Register, Contact, DB Records)
- `static/css/styles.css` — Responsive styling
- `static/js/main.js` — Interactive filtering, form submission, and DB table updates
- `.env` — Local MySQL Workbench connection credentials

## Setup & Run Instructions

1. **Configure MySQL Credentials**
   Open `.env` and set `MYSQL_PASSWORD` (and `MYSQL_USER` / `MYSQL_PORT` if different) to match your local MySQL Server / MySQL Workbench connection:
   ```env
   MYSQL_HOST=127.0.0.1
   MYSQL_PORT=3306
   MYSQL_USER=root
   MYSQL_PASSWORD=your_mysql_password
   MYSQL_DATABASE=aim_computers_db
   ```

2. **(Optional) Run `schema.sql` in MySQL Workbench**
   The Flask app creates `aim_computers_db` and its tables automatically on startup, or you can open `schema.sql` in **MySQL Workbench** (`File -> Open SQL Script...`) and execute it manually.

3. **Start the Website**
   ```powershell
   cd C:\Users\amktn\.gemini\antigravity\scratch\aim-computers
   python app.py
   ```
   Open **http://127.0.0.1:5050** in your browser.

4. **View Registered Data in MySQL Workbench**
   Open MySQL Workbench, connect to your local MySQL instance, and run:
   ```sql
   USE aim_computers_db;
   SELECT * FROM registrations ORDER BY registered_at DESC;
   SELECT * FROM contact_messages ORDER BY created_at DESC;
   ```
