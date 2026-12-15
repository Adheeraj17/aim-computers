-- ============================================================
-- AIM COMPUTERS - MySQL Database Schema
-- Compatible with MySQL Server 8.x / 9.x & MySQL Workbench
-- ============================================================

CREATE DATABASE IF NOT EXISTS aim_computers_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE aim_computers_db;

-- 1. Courses Catalog Table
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
);

-- 2. Student Registrations Table (Viewed in MySQL Workbench)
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
);

-- 3. Contact / Inquiry Messages Table
CREATE TABLE IF NOT EXISTS contact_messages (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(150) NOT NULL,
  phone VARCHAR(20) DEFAULT '',
  subject VARCHAR(150) NOT NULL,
  message TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Seed the 12 Courses from the AIM COMPUTERS Curriculum
INSERT INTO courses (code, title, category, duration, level, fee_inr, description, topics)
VALUES
  ('MS-OFFICE', 'MS - Office', 'Office & Accounting', '2 Months', 'Beginner', 3500,
   'Complete office productivity mastery for students, job seekers, and administrative professionals.',
   'MS Word, MS Excel (Formulas & Charts), MS PowerPoint, MS Access, Internet & Email'),
  ('PHOTOSHOP', 'Photoshop', 'Design & Web', '2 Months', 'Beginner to Intermediate', 4500,
   'Creative photo editing, retouching, color correction, and social media/print graphics using Adobe Photoshop.',
   'Layers & Masks, Photo Retouching, Color Grading, Poster & Banner Design, Typography'),
  ('TALLY', 'Tally', 'Office & Accounting', '3 Months', 'Beginner to Professional', 5000,
   'Practical computerized accounting, inventory management, and taxation with TallyPrime & GST.',
   'Company Creation, Ledgers & Vouchers, Inventory, GST Billing & Returns, TDS & Payroll'),
  ('DTP', 'DTP', 'Design & Web', '3 Months', 'Beginner to Intermediate', 5000,
   'Desktop Publishing training for print media, brochures, wedding cards, books, and commercial layouts.',
   'Adobe PageMaker, CorelDRAW, Adobe Photoshop, Print Pre-press, Flex & Brochure Design'),
  ('WEB-DESIGN', 'Web Designing', 'Design & Web', '3 Months', 'Beginner to Intermediate', 6500,
   'Build responsive, modern websites from scratch with clean layouts, styling, and interactive scripts.',
   'HTML5 Semantic Markup, CSS3 & Flexbox/Grid, JavaScript Basics, Responsive Design, Hosting'),
  ('DCA-PGDCA', 'DCA / PGDCA', 'Diploma', '6 / 12 Months', 'Comprehensive Diploma', 12000,
   'Career-ready Diploma and Post Graduate Diploma covering computer fundamentals, office tools, programming, and databases.',
   'Computer Fundamentals, MS Office, Tally, Web Designing, C Programming, DBMS & Project'),
  ('C-LANG', 'C', 'Programming & DB', '2 Months', 'Foundation', 4000,
   'Build rock-solid programming logic with procedural C programming and memory fundamentals.',
   'Variables & Control Flow, Functions & Recursion, Arrays & Strings, Pointers, Structures & Files'),
  ('CPP-LANG', 'C++', 'Programming & DB', '2 Months', 'Intermediate', 4500,
   'Master Object-Oriented Programming (OOP) and core software design principles using C++.',
   'Classes & Objects, Constructors, Inheritance & Polymorphism, Operator Overloading, Templates & STL'),
  ('JAVA', 'JAVA', 'Programming & DB', '3 Months', 'Intermediate', 6500,
   'Industry-standard Java development covering Core Java, OOP, exception handling, and database connectivity.',
   'Core Java & JVM, OOP Principles, Packages & Interfaces, Collections Framework, Exception Handling & JDBC'),
  ('PYTHON', 'Python', 'Programming & DB', '3 Months', 'Beginner to Intermediate', 6500,
   'Learn versatile Python programming for scripting, automation, data handling, and backend web foundations.',
   'Python Syntax & Data Types, Functions & Modules, File Handling, OOP in Python, Database & Project'),
  ('DATA-STRUCT', 'Data Structures', 'Programming & DB', '3 Months', 'Intermediate to Advanced', 6000,
   'Strengthen problem-solving and technical interview readiness with core data structures and algorithms.',
   'Complexity Analysis, Arrays & Linked Lists, Stacks & Queues, Trees & Graphs, Searching & Sorting'),
  ('ORACLE-DBMS', 'ORACLE (DBMS)', 'Programming & DB', '3 Months', 'Intermediate', 6000,
   'Design and query enterprise relational databases using Oracle Database, SQL, and PL/SQL.',
   'RDBMS & ER Modeling, Normalization, SQL Queries & Joins, Views & Indexes, PL/SQL Procedures & Triggers')
ON DUPLICATE KEY UPDATE
  title = VALUES(title),
  category = VALUES(category),
  duration = VALUES(duration),
  level = VALUES(level),
  fee_inr = VALUES(fee_inr),
  description = VALUES(description),
  topics = VALUES(topics);
