import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv('DB_HOST'),
    port=int(os.getenv('DB_PORT', 3306)),
    user=os.getenv('DB_USER'),
    password=os.getenv('DB_PASS'),
    database=os.getenv('DB_NAME')
)

cursor = conn.cursor()
cursor.execute('''
SELECT 
    e.id as enrollment_id,
    s.id as student_id,
    s.first_name,
    s.last_name,
    c.course_code,
    c.course_name,
    e.enrollment_date
FROM enrollments e
JOIN students s ON e.student_id = s.id
JOIN courses c ON e.course_id = c.id
ORDER BY s.id, e.id
LIMIT 30
''')
results = cursor.fetchall()
print('Sample Enrollments:')
print('-' * 100)
for row in results:
    enrollment_id = row[0]
    student_id = row[1]
    student_name = f"{row[2]} {row[3]}"
    course_code = row[4]
    course_name = row[5]
    enrollment_date = row[6]
    print(f"Enrollment ID: {enrollment_id:3d} | Student: {student_id:3d} ({student_name:20s}) | Course: {course_code:10s} ({course_name:15s}) | Date: {enrollment_date}")

cursor.close()
conn.close()
