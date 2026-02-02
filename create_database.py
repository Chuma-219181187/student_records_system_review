#!/usr/bin/env python
"""Create the Railway MySQL database if it doesn't exist"""
import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

# Connect without database first to create it
conn = mysql.connector.connect(
    host=os.getenv('DB_HOST'),
    port=int(os.getenv('DB_PORT', 3306)),
    user=os.getenv('DB_USER'),
    password=os.getenv('DB_PASS')
)

cursor = conn.cursor()
db_name = os.getenv('DB_NAME')
cursor.execute(f'CREATE DATABASE IF NOT EXISTS `{db_name}`')
print(f'✅ Database {db_name} created successfully')
conn.close()
