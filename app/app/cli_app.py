import mysql.connector
from dotenv import load_dotenv
import os
import csv
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from datetime import datetime

# ------------------ ENV + DB ------------------
load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv('DB_HOST'),
    port=int(os.getenv('DB_PORT', 3306)),
    user=os.getenv('DB_USER'),
    password=os.getenv('DB_PASS'),
    database=os.getenv('DB_NAME')
)
cur = conn.cursor()
print(f"✅ Connected to MySQL: {os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}")


# ------------------ VALIDATION ------------------
def validate_email(email):
    return "@" in email and "." in email

def validate_date(date_text):
    try:
        datetime.strptime(date_text, "%Y-%m-%d")
        return True
    except ValueError:
        return False

# ------------------ CRUD OPERATIONS ------------------
def add_student():
    print("\n➕ Add Student")
    first = input("First name: ")
    last = input("Last name: ")
    email = input("Email: ")
    dob = input("DOB (YYYY-MM-DD): ")

    if not validate_email(email):
        print("❌ Invalid email.")
        return

    if not validate_date(dob):
        print("❌ Invalid date format.")
        return

    try:
        cur.execute("""
            INSERT INTO students(first_name, last_name, email, dob)
            VALUES (%s, %s, %s, %s)
        """, (first, last, email, dob))
        conn.commit()
        print("✅ Student added successfully.")
    except Exception as e:
        conn.rollback()
        print("❌ Error:", e)


def enroll_student():
    print("\n📘 Enroll Student in Course")
    
    # First verify student exists
    student_id = input("Student ID: ")
    cur.execute("SELECT id, first_name, last_name FROM students WHERE id = %s", (student_id,))
    student = cur.fetchone()
    
    if not student:
        print(f"❌ Student ID {student_id} not found.")
        return
    
    print(f"✅ Student: {student[1]} {student[2]}")
    
    # Show available courses
    print("\n📚 Available Courses:")
    cur.execute("SELECT id, course_code, course_name, credits FROM courses ORDER BY id")
    courses = cur.fetchall()
    
    if not courses:
        print("❌ No courses available.")
        return
    
    for course in courses:
        print(f"  ID {course[0]}: {course[1]} - {course[2]} ({course[3]} credits)")
    
    course_id = input("\nSelect Course ID: ")
    
    # Verify course exists
    cur.execute("SELECT id FROM courses WHERE id = %s", (course_id,))
    course = cur.fetchone()
    
    if not course:
        print(f"❌ Course ID {course_id} not found.")
        return

    try:
        cur.execute("""
            INSERT INTO enrollments(student_id, course_id, enrollment_date)
            VALUES (%s, %s, CURDATE())
        """, (student_id, course_id))
        conn.commit()
        print("✅ Enrollment successful.")
    except Exception as e:
        conn.rollback()
        if "1062" in str(e):  # Duplicate entry error
            print("❌ Error: Student is already enrolled in this course.")
        else:
            print("❌ Error:", e)


def record_grade():
    print("\n📝 Record Grade")
    enrollment_id = input("Enrollment ID: ")
    grade = float(input("Grade (0–100): "))

    if grade < 0 or grade > 100:
        print("❌ Grade must be between 0 and 100.")
        return

    try:
        # First, get the student_id and course_id from the enrollment
        cur.execute("""
            SELECT student_id, course_id FROM enrollments WHERE id = %s
        """, (enrollment_id,))
        enrollment = cur.fetchone()
        
        if not enrollment:
            print("❌ Enrollment not found.")
            return
        
        student_id, course_id = enrollment
        
        # Now insert/update the grade
        cur.execute("""
            INSERT INTO grades(student_id, course_id, grade, date_graded)
            VALUES (%s, %s, %s, CURDATE())
            ON DUPLICATE KEY UPDATE grade = VALUES(grade)
        """, (student_id, course_id, grade))
        conn.commit()
        print("✅ Grade recorded.")
    except Exception as e:
        conn.rollback()
        print("❌ Error:", e)


def mark_attendance():
    print("\n📅 Mark Attendance")
    enrollment_id = input("Enrollment ID: ")
    date = input("Date (YYYY-MM-DD): ")
    status = input("Status (Present / Absent / Late): ")

    if not validate_date(date):
        print("❌ Invalid date.")
        return

    if status not in ["Present", "Absent", "Late"]:
        print("❌ Invalid status.")
        return

    try:
        cur.execute("""
            INSERT INTO attendance(enrollment_id, attendance_date, status)
            VALUES (%s, %s, %s)
        """, (enrollment_id, date, status))
        conn.commit()
        print("✅ Attendance recorded.")
    except Exception as e:
        conn.rollback()
        print("❌ Error:", e)

# ------------------ REPORTS ------------------
def generate_csv_report():
    print("\n📊 Generate CSV Report")

    cur.execute("""
        SELECT s.id, s.first_name, s.last_name,
               c.course_name, g.grade
        FROM students s
        JOIN enrollments e ON e.student_id = s.id
        JOIN courses c ON c.id = e.course_id
        LEFT JOIN grades g ON g.student_id = s.id AND g.course_id = e.course_id
    """)

    rows = cur.fetchall()

    with open("student_report.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Student ID", "First Name", "Last Name", "Course", "Grade"])
        writer.writerows(rows)

    print("✅ CSV report generated: student_report.csv")


def generate_pdf_transcript():
    print("\n📄 Generate PDF Transcript")
    student_id = input("Student ID: ")

    # Fetch student details
    cur.execute("""
        SELECT id, first_name, last_name, email, dob
        FROM students WHERE id = %s
    """, (student_id,))
    student = cur.fetchone()

    if not student:
        print("❌ Student not found.")
        return

    # Fetch enrollments with grades
    cur.execute("""
        SELECT 
            c.course_name, 
            c.course_code,
            c.credits,
            COALESCE(g.grade, 0) as grade,
            e.enrollment_date
        FROM enrollments e
        JOIN courses c ON c.id = e.course_id
        LEFT JOIN grades g ON g.student_id = e.student_id AND g.course_id = e.course_id
        WHERE e.student_id = %s
        ORDER BY e.enrollment_date
    """, (student_id,))
    records = cur.fetchall()

    # Create PDF
    file_name = f"transcript_{student_id}.pdf"
    pdf = canvas.Canvas(file_name, pagesize=A4)
    
    # Set up margins
    margin_left = 50
    margin_right = 50
    page_width = A4[0]
    page_height = A4[1]
    
    # Header
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(margin_left, page_height - 50, "STUDENT TRANSCRIPT")
    
    pdf.setFont("Helvetica", 10)
    y = page_height - 80
    
    # Student Information Section
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(margin_left, y, "STUDENT INFORMATION")
    y -= 15
    
    pdf.setFont("Helvetica", 10)
    pdf.drawString(margin_left, y, f"Student ID: {student[0]}")
    y -= 12
    pdf.drawString(margin_left, y, f"Name: {student[1]} {student[2]}")
    y -= 12
    pdf.drawString(margin_left, y, f"Email: {student[3]}")
    y -= 12
    pdf.drawString(margin_left, y, f"Date of Birth: {student[4]}")
    y -= 20
    
    # Academic Records Section
    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(margin_left, y, "ACADEMIC RECORDS")
    y -= 15
    
    if not records:
        pdf.setFont("Helvetica", 10)
        pdf.drawString(margin_left, y, "No course enrollments found.")
        y -= 12
    else:
        # Column headers
        pdf.setFont("Helvetica-Bold", 9)
        pdf.drawString(margin_left, y, "Course Name")
        pdf.drawString(margin_left + 180, y, "Code")
        pdf.drawString(margin_left + 240, y, "Credits")
        pdf.drawString(margin_left + 300, y, "Grade")
        y -= 12
        
        # Draw separator line
        pdf.setLineWidth(0.5)
        pdf.line(margin_left, y + 5, page_width - margin_right, y + 5)
        y -= 10
        
        # Course records
        pdf.setFont("Helvetica", 9)
        total_credits = 0
        total_grade_points = 0
        graded_count = 0
        
        for course_name, course_code, credits, grade, enrollment_date in records:
            if y < 80:  # Check if we need a new page
                pdf.showPage()
                y = page_height - 50
                pdf.setFont("Helvetica", 9)
            
            # Display course information
            pdf.drawString(margin_left, y, str(course_name)[:40])
            pdf.drawString(margin_left + 180, y, str(course_code))
            pdf.drawString(margin_left + 240, y, str(credits))
            
            # Display grade or "Not Graded" (grade is 0 if NULL)
            try:
                grade_value = float(grade)
                if grade_value > 0:
                    grade_display = f"{int(grade_value)}"
                    pdf.drawString(margin_left + 300, y, grade_display)
                    # Calculate for GPA
                    total_credits += int(credits)
                    total_grade_points += grade_value * int(credits)
                    graded_count += 1
                else:
                    pdf.drawString(margin_left + 300, y, "Not Graded")
            except (ValueError, TypeError):
                pdf.drawString(margin_left + 300, y, "Not Graded")
            
            y -= 12
        
        # Calculate and display GPA
        y -= 10
        pdf.setFont("Helvetica-Bold", 10)
        if graded_count > 0:
            gpa = total_grade_points / total_credits if total_credits > 0 else 0
            pdf.drawString(margin_left, y, f"GPA: {gpa:.2f}")
        else:
            pdf.drawString(margin_left, y, "GPA: No graded courses")
    
    # Footer
    pdf.setFont("Helvetica", 8)
    pdf.drawString(margin_left, 30, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    pdf.save()
    print(f"✅ PDF transcript generated: {file_name}")

# ------------------ MENU ------------------
def menu():
    while True:
        print("""
=============================
STUDENT RECORDS CLI SYSTEM
=============================
1. Add Student
2. Enroll Student
3. Record Grade
4. Mark Attendance
5. Generate CSV Report
6. Generate PDF Transcript
0. Exit
""")
        choice = input("Select option: ")

        if choice == "1":
            add_student()
        elif choice == "2":
            enroll_student()
        elif choice == "3":
            record_grade()
        elif choice == "4":
            mark_attendance()
        elif choice == "5":
            generate_csv_report()
        elif choice == "6":
            generate_pdf_transcript()
        elif choice == "0":
            print("👋 Exiting system.")
            break
        else:
            print("❌ Invalid choice.")

    conn.close()

# ------------------ RUN ------------------
if __name__ == "__main__":
    menu()
