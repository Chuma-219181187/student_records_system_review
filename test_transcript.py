# test_transcript.py
"""
Quick test script to verify PDF transcript generation works
"""

import pyodbc
from dotenv import load_dotenv
import os
from unittest import mock

load_dotenv()

conn_str = f"""
Driver={{ODBC Driver 17 for SQL Server}};
Server=tcp:{os.getenv('DB_HOST')},1433;
Database={os.getenv('DB_NAME')};
Uid={os.getenv('DB_USER')};
Pwd={os.getenv('DB_PASS')};
Encrypt=yes;
TrustServerCertificate=no;
Connection Timeout=30;
"""

try:
    conn = pyodbc.connect(conn_str)
    cur = conn.cursor()
    
    # Get first student
    cur.execute("SELECT TOP 1 student_id, first_name, last_name FROM students")
    student = cur.fetchone()
    
    if student:
        print(f"✅ Found student: {student[1]} {student[2]} (ID: {student[0]})")
        print(f"\nGenerating transcript for Student ID: {student[0]}...")
        
        # Test transcript generation using the cli_app function
        from app.cli_app import generate_pdf_transcript
        
        with mock.patch('builtins.input', return_value=str(student[0])):
            generate_pdf_transcript()
        
        # Verify file was created
        pdf_file = f"transcript_{student[0]}.pdf"
        if os.path.exists(pdf_file):
            file_size = os.path.getsize(pdf_file)
            print(f"✅ PDF file created: {pdf_file} ({file_size} bytes)")
        else:
            print(f"❌ PDF file not found: {pdf_file}")
    else:
        print("❌ No students found in database. Run setup_sample_data.py first.")
    
    conn.close()
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
