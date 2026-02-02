# setup_sample_data.py
"""
Setup script to populate the database with sample data
Run this script once to initialize the database with students, courses, enrollments, and grades
"""

import mysql.connector
from dotenv import load_dotenv
import os
import csv
from datetime import datetime, timedelta
import random

load_dotenv()

# Connect to database
try:
    conn = mysql.connector.connect(
        host=os.getenv('DB_HOST'),
        port=int(os.getenv('DB_PORT', 3306)),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASS'),
        database=os.getenv('DB_NAME')
    )
    cur = conn.cursor()
    print("✅ Database connection successful")
except Exception as e:
    print(f"❌ Connection failed: {e}")
    exit(1)

# Step 1: Load students from CSV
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
except Exception as e:
    print(f"❌ Error loading students: {e}")

# Step 2: Load courses from CSV
print("📖 Loading Courses...")
try:
    with open("data/courses.csv", "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                cur.execute("""
                    INSERT INTO courses(course_name, course_code, credits)
                    VALUES (%s, %s, %s)
                """, (row['course_name'], row['course_code'], int(row['credits'])))
            except mysql.connector.Error:
                pass  # Course might already exist
    conn.commit()
    print("✅ Courses loaded")
except Exception as e:
    print(f"❌ Error loading courses: {e}")

# Step 3: Create sample enrollments and grades
print("📝 Creating Enrollments and Grades...")
try:
    # Get all students
    cur.execute("SELECT id FROM students")
    student_ids = [row[0] for row in cur.fetchall()]
    
    # Get all courses
    cur.execute("SELECT id FROM courses")
    course_ids = [row[0] for row in cur.fetchall()]
    
    if student_ids and course_ids:
        # Create enrollments for each student in 2-3 random courses
        for student_id in student_ids:
            selected_courses = random.sample(course_ids, random.randint(2, 3))
            for course_id in selected_courses:
                try:
                    # Create enrollment
                    enrollment_date = (datetime.now() - timedelta(days=random.randint(30, 365))).strftime("%Y-%m-%d")
                    cur.execute("""
                        INSERT INTO enrollments(student_id, course_id, enrollment_date)
                        VALUES (%s, %s, %s)
                    """, (student_id, course_id, enrollment_date))
                    
                    # Create grade for the enrollment
                    grade = random.randint(60, 100)
                    cur.execute("""
                        INSERT INTO grades(student_id, course_id, grade, date_graded)
                        VALUES (%s, %s, %s, CURDATE())
                    """, (student_id, course_id, grade))
                except mysql.connector.Error:
                    pass  # Enrollment might already exist
        
        conn.commit()
        print("✅ Enrollments and grades created")
    else:
        print("⚠️ No students or courses found in database")
except Exception as e:
    print(f"❌ Error creating enrollments: {e}")

# Step 4: Verify data
print("\n📊 Data Summary:")
try:
    cur.execute("SELECT COUNT(*) FROM students")
    student_count = cur.fetchone()[0]
    print(f"  Students: {student_count}")
    
    cur.execute("SELECT COUNT(*) FROM courses")
    course_count = cur.fetchone()[0]
    print(f"  Courses: {course_count}")
    
    cur.execute("SELECT COUNT(*) FROM enrollments")
    enrollment_count = cur.fetchone()[0]
    print(f"  Enrollments: {enrollment_count}")
    
    cur.execute("SELECT COUNT(*) FROM grades")
    grade_count = cur.fetchone()[0]
    print(f"  Grades: {grade_count}")
except Exception as e:
    print(f"❌ Error fetching summary: {e}")

conn.close()
print("\n✅ Setup complete!")
