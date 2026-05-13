import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_management.settings')
django.setup()

from django.contrib.auth.models import User
from students.models import StudentProfile, LecturerProfile, Course, Department

# Get/create departments
cs_dept = Department.objects.get(code='CS')

print("=" * 60)
print("SETTING UP TEST ACCOUNTS")
print("=" * 60)

# Create test student
student_user, created = User.objects.get_or_create(
    username='student01@test.com',
    defaults={
        'email': 'student01@test.com',
        'first_name': 'John',
        'last_name': 'Student'
    }
)
if created:
    student_user.set_password('password123')
    student_user.save()
    print(f"[NEW USER] {student_user.username}")
else:
    print(f"[EXISTS] {student_user.username}")

student_profile, created = StudentProfile.objects.get_or_create(
    user=student_user,
    defaults={
        'roll_number': 'STU001',
        'department': cs_dept
    }
)
if created:
    student_profile.generate_qr_code()
    student_profile.save()
    print(f"[NEW PROFILE] Student: {student_profile.roll_number}")
else:
    print(f"[EXISTS] Student: {student_profile.roll_number}")

# Create test lecturer
lecturer_user, created = User.objects.get_or_create(
    username='lecturer01@test.com',
    defaults={
        'email': 'lecturer01@test.com',
        'first_name': 'Dr',
        'last_name': 'Lecturer'
    }
)
if created:
    lecturer_user.set_password('password123')
    lecturer_user.save()
    print(f"[NEW USER] {lecturer_user.username}")
else:
    print(f"[EXISTS] {lecturer_user.username}")

lecturer_profile, created = LecturerProfile.objects.get_or_create(
    user=lecturer_user,
    defaults={
        'employee_id': 'EMP001',
        'department': cs_dept
    }
)
if created:
    print(f"[NEW PROFILE] Lecturer: {lecturer_profile.employee_id}")
else:
    print(f"[EXISTS] Lecturer: {lecturer_profile.employee_id}")

# Create sample course
course, created = Course.objects.get_or_create(
    code='CS101',
    defaults={
        'name': 'Introduction to Programming',
        'department': cs_dept,
        'lecturer': lecturer_profile,
        'credits': 3
    }
)
if created:
    print(f"[NEW COURSE] {course.code} - {course.name}")
else:
    print(f"[EXISTS] {course.code}")

# Enroll student in course
from students.models import CourseEnrollment
enrollment, created = CourseEnrollment.objects.get_or_create(
    student=student_profile,
    course=course,
    defaults={'status': 'enrolled'}
)
if created:
    print(f"[ENROLLED] {student_profile.roll_number} in {course.code}")
else:
    print(f"[ALREADY ENROLLED] {student_profile.roll_number} in {course.code}")

print("\n" + "=" * 60)
print("TEST CREDENTIALS")
print("=" * 60)
print("STUDENT:")
print("  Email: student01@test.com")
print("  Password: password123")
print("  Roll Number: STU001")
print("\nLECTURER:")
print("  Email: lecturer01@test.com")
print("  Password: password123")
print("  Employee ID: EMP001")
print("\nCOURSE:")
print("  Code: CS101")
print("  Name: Introduction to Programming")
print("=" * 60)
