#!/usr/bin/env python
"""
Setup script for MySQL on Railway
Creates tables and loads sample data into Railway MySQL database
"""
import mysql.connector
import csv
from datetime import datetime, timedelta
import random
import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = int(os.getenv('DB_PORT', 3306))
DB_NAME = os.getenv('DB_NAME', 'student-records')
DB_USER = os.getenv('DB_USER', 'root')
DB_PASS = os.getenv('DB_PASS', 'password')

# Connect to MySQL database
try:
    conn = mysql.connector.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME
    )
    cur = conn.cursor()
    print(f"✅ Connected to MySQL: {DB_HOST}:{DB_PORT}/{DB_NAME}")
except mysql.connector.Error as err:
    print(f"❌ Failed to connect to MySQL: {err}")
    exit(1)

print("Creating database tables...")

# Create tables
cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INT AUTO_INCREMENT PRIMARY KEY,
        first_name VARCHAR(100) NOT NULL,
        last_name VARCHAR(100) NOT NULL,
        email VARCHAR(120) UNIQUE,
        dob DATE
    )
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS courses (
        id INT AUTO_INCREMENT PRIMARY KEY,
        course_code VARCHAR(50) UNIQUE NOT NULL,
        course_name VARCHAR(150) NOT NULL,
        credits INT,
        instructor VARCHAR(100)
    )
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS enrollments (
        id INT AUTO_INCREMENT PRIMARY KEY,
        student_id INT,
        course_id INT,
        enrollment_date DATE,
        FOREIGN KEY (student_id) REFERENCES students(id),
        FOREIGN KEY (course_id) REFERENCES courses(id)
    )
""")

cur.execute("""
    CREATE TABLE IF NOT EXISTS grades (
        id INT AUTO_INCREMENT PRIMARY KEY,
        student_id INT,
        course_id INT,
        grade DECIMAL(5,2),
        date_graded DATE,
        FOREIGN KEY (student_id) REFERENCES students(id),
        FOREIGN KEY (course_id) REFERENCES courses(id)
    )
""")

conn.commit()
print("✅ Tables created successfully")

# Load students from CSV
print("\n📚 Loading Students...")
try:
    with open("data/students.csv", "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                cur.execute("""
                    INSERT INTO students(first_name, last_name, email, dob)
                    VALUES (%s, %s, %s, %s)
                """, (row['first_name'], row['last_name'], row['email'], row['dob']))
            except mysql.connector.Error:
                pass  # Student might already exist
    conn.commit()
    print("✅ Students loaded")
except FileNotFoundError:
    print("⚠️  students.csv not found - skipping")

# Load courses from CSV
print("\n📖 Loading Courses...")
try:
    with open("data/courses.csv", "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                cur.execute("""
                    INSERT INTO courses(course_code, course_name, credits, instructor)
                    VALUES (%s, %s, %s, %s)
                """, (row.get('course_code'), row.get('course_name'), row.get('credits'), row.get('instructor')))
            except mysql.connector.Error:
                pass
    conn.commit()
    print("✅ Courses loaded")
except FileNotFoundError:
    print("⚠️  courses.csv not found - skipping")

conn.close()
print(f"\n✅ Database setup complete! Database: {DB_NAME} on {DB_HOST}:{DB_PORT}")
