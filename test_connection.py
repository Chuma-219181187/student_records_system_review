#!/usr/bin/env python
"""Test Railway MySQL Database connection"""
import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

db_host = os.getenv('DB_HOST')
db_port = int(os.getenv('DB_PORT', 3306))
db_name = os.getenv('DB_NAME')
db_user = os.getenv('DB_USER')
db_pass = os.getenv('DB_PASS')

print("Testing Railway MySQL Database Connection...")
print(f"  Server: {db_host}:{db_port}")
print(f"  Database: {db_name}")
print(f"  User: {db_user}")
print()

try:
    conn = mysql.connector.connect(
        host=db_host,
        port=db_port,
        user=db_user,
        password=db_pass,
        database=db_name
    )
    print("✅ Connection successful!")
    
    # Verify connection by running a simple query
    cursor = conn.cursor()
    cursor.execute("SELECT 1 as test")
    result = cursor.fetchone()
    if result:
        print("✅ Query test successful!")
    conn.close()
    
except Exception as e:
    print(f"❌ Connection failed: {e}")
    print("\n⚠️  Railway MySQL Connection Tips:")
    print("   - Verify your Railway MySQL credentials are correct")
    print("   - Check that the Railway MySQL service is running")
    print("   - Ensure your .env file has the correct DB_HOST, DB_PORT, DB_USER, and DB_PASS")
    print("   - Add your current IP address to 'Client IP'")
    print("\n💡 Alternative: Check if 'Allow Azure services...' is enabled")
