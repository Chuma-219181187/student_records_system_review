#!/usr/bin/env python
"""Check database schema and data"""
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

# Check courses table structure
print('📋 COURSES TABLE STRUCTURE:')
cursor.execute("""
    SELECT COLUMN_NAME, COLUMN_TYPE, COLUMN_KEY
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_NAME = 'courses' AND TABLE_SCHEMA = DATABASE()
""")
for row in cursor.fetchall():
    print(f'  {row[0]}: {row[1]} (Key: {row[2]})')

# Check how many courses exist
print('\n📊 COURSES DATA:')
cursor.execute('SELECT COUNT(*) FROM courses')
count = cursor.fetchone()[0]
print(f'  Total courses: {count}')

if count > 0:
    print('\n  Sample courses:')
    cursor.execute('SELECT * FROM courses LIMIT 5')
    for row in cursor.fetchall():
        print(f'    {row}')
else:
    print('  ❌ No courses found in database!')

# Check enrollments table structure
print('\n📋 ENROLLMENTS TABLE STRUCTURE:')
cursor.execute("""
    SELECT COLUMN_NAME, COLUMN_TYPE, COLUMN_KEY
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_NAME = 'enrollments' AND TABLE_SCHEMA = DATABASE()
""")
for row in cursor.fetchall():
    print(f'  {row[0]}: {row[1]} (Key: {row[2]})')

# Check students table
print('\n📋 STUDENTS TABLE:')
cursor.execute('SELECT COUNT(*) FROM students')
count = cursor.fetchone()[0]
print(f'  Total students: {count}')

conn.close()
