#!/usr/bin/env python
"""Test enrollment functionality"""
from app.cli_app import enroll_student
from unittest import mock

print("Testing Enrollment with Valid Course ID...\n")

# Test with student ID 1 and course ID 1
with mock.patch('builtins.input', side_effect=['1', '1']):
    print("Test: Enroll Student 1 in Course 1")
    enroll_student()

print("\n" + "="*50)
print("Testing Enrollment with Invalid Course ID...\n")

# Test with invalid course ID
with mock.patch('builtins.input', side_effect=['1', '999']):
    print("Test: Enroll Student 1 in Invalid Course 999")
    enroll_student()

print("\n" + "="*50)
print("✅ Test complete!")
