ROLE-BASED ACCESS CONTROL SYSTEM
=================================

Complete implementation of Student, Lecturer, and Admin roles.


SYSTEM ARCHITECTURE
===================

1. USER ROLES:
   - Student: Can scan QR, mark attendance, view history
   - Lecturer: Can create sessions, generate QR, monitor attendance
   - Admin: Full system management

2. DATABASE MODELS:
   - Department: Organize courses by department
   - Course: Course information and enrollment
   - StidentProfile: Extended student data with QR code
   - LecturerProfile: Lecturer information
   - AttendanceSession: Lecturer-controlled attendance sessions
   - Attendance: Attendance records
   - CourseEnrollment: Student course enrollment
   - Notification: System notifications


STUDENT ROLE FEATURES
====================

What Students Can Do:
✓ Register / Login
  - Self-registration at /register/student/
  - Auto QR code generation
  - Secure password storage

✓ Scan QR Codes
  - Scan dynamic QR codes (10-30 sec refresh)
  - Real-time validation
  - Mobile-friendly interface

✓ Mark Attendance
  - Auto-mark after successful scan
  - One attendance per session per day
  - Receives notifications

✓ View Attendance History
  - All attendance records
  - Filter by course/date
  - Attendance percentage tracking

✓ Profile Management
  - View personal details
  - Download own QR code
  - See courses enrolled

Student URLs:
- /register/student/ - Registration
- /student/dashboard/ - Main dashboard
- /student/scan-qr/ - Scan QR code
- /student/attendance-history/ - View history


LECTURER ROLE FEATURES
======================

What Lecturers Can Do:
✓ Register / Login
  - Self-registration at /register/lecturer/
  - Employee ID creation
  - Department assignment

✓ Generate Dynamic QR Codes
  - Automatic generation for sessions
  - 10-30 second refresh
  - Security tokens validate QR

✓ Start / End Attendance Session
  - Create session for specific course
  - Control session status (scheduled, active, ended)
  - Time-based session management

✓ Monitor Attendance in Real-Time
  - See who has scanned
  - Live attendance percentage
  - Attendance dashboard

✓ View & Manage Records
  - Full attendance lists
  - Filter by date/student/course
  - Export functionality (future)

✓ Generate Reports
  - Daily attendance reports
  - Course-wise summaries
  - Student attendance stats

✓ Manage Students
  - View enrolled students
  - Track attendance per student
  - Course roster management

Lecturer URLs:
- /register/lecturer/ - Registration
- /lecturer/dashboard/ - Main dashboard
- /lecturer/create-session/ - Create attendance session


ADMIN ROLE FEATURES
===================

What Admin Can Do:
✓ Manage All Users
  - Create/Edit/Delete students
  - Create/Edit/Delete lecturers
  - Manage user permissions

✓ Manage Courses & Departments
  - Create/Edit/Delete departments
  - Add/Edit courses
  - Assign lecturers to courses

✓ Monitor System Activity
  - View all attendance records
  - Track student enrollments
  - View system notifications

✓ Maintain Database
  - Admin panel at /admin/
  - Full model management
  - Database maintenance


ROLE-BASED ACCESS CONTROL
=========================

Decorators for View Protection:

@student_required
  - Checks for active StudentProfile
  - Redirects to login if not student
  - Usage: Mark @student_required above view function

@lecturer_required
  - Checks for active LecturerProfile
  - Redirects to login if not lecturer

@admin_required
  - Checks is_staff or is_superuser
  - Staff/admin only access

@student_or_lecturer_required
  - Allows both student and lecturer access

Example Implementation:
```python
@student_required
def student_dashboard(request):
    # Only students can access
    ...

@lecturer_required
def create_attendance_session(request):
    # Only lecturers can access
    ...
```


AUTHENTICATION FLOW
===================

1. Registration:
   User chooses Student or Lecturer
   → Fills registration form
   → Creates User + Profile
   → Auto QR code generation (students)
   → Redirected to login

2. Login:
   Enters email + password
   → Django authenticates
   → Checks user profile type
   → Redirects to appropriate dashboard

3. Dashboard:
   Student → Student dashboard
   Lecturer → Lecturer dashboard
   Admin → Admin panel


DATABASE SCHEMA
===============

Department:
  - id (UUID)
  - name (unique)
  - code (unique)
  - description

Course:
  - id (UUID)
  - code (unique)
  - name
  - department (FK)
  - lecturer (FK to LecturerProfile)
  - credits, max_students

StudentProfile:
  - id (UUID)
  - user (OneToOne FK)
  - roll_number (unique)
  - department (FK)
  - qr_code, qr_token
  - qr_refresh_time

LecturerProfile:
  - id (UUID)
  - user (OneToOne FK)
  - employee_id (unique)
  - department (FK)
  - phone, office, qualification

AttendanceSession:
  - id (UUID)
  - course (FK)
  - lecturer (FK)
  - date, start_time, end_time
  - status (scheduled/active/ended)
  - qr_refresh_interval

Attendance:
  - id (UUID)
  - student (FK to StudentProfile)
  - course (FK)
  - session (FK to AttendanceSession)
  - date, time, timestamp
  - status (Present/Absent/Late)
  - qr_token_used, user_ip

CourseEnrollment:
  - id (UUID)
  - student (FK)
  - course (FK)
  - status (enrolled/completed/dropped)

Notification:
  - id (UUID)
  - recipient (FK to User)
  - notification_type
  - title, message
  - is_read


API ENDPOINTS
=============

Mark Attendance by QR Scan:
POST /api/mark-attendance/<session_id>/
Body: {"token": "qr_token"}
Returns: {success, message, timestamp}

Requires:
- User is authenticated student
- Session is active
- QR token is valid
- Not already marked for this session today

Permissions:
- @student_required decorator
- Token validation
- One per day per session


NOTIFICATION SYSTEM
===================

Notification Types:
- attendance_marked: When attendance is recorded
- session_started: When lecturer starts session
- session_ended: When lecturer ends session
- low_attendance: Alert for low attendance
- course_enrolled: When enrolled in course

Automatic Notifications:
✓ Sent when student marks attendance
✓ Includes course name and status
✓ Stored in database for review


QUICK START FOR ROLES
====================

CREATE ADMIN:
python manage.py createsuperuser
- Create superuser account for admin access

REGISTER STUDENT:
1. Go to /register/student/
2. Choose department
3. Enter roll number, name, email, password
4. Auto QR code generated
5. Login to access dashboard

REGISTER LECTURER:
1. Go to /register/lecturer/
2. Choose department
3. Enter employee ID, name, email, password
4. Login to access dashboard

CREATE COURSE:
1. Login as admin at /admin/
2. Go to Courses
3. Add new course
4. Assign lecturer and department

ENROLL STUDENT:
1. Create CourseEnrollment records
2. Link student to course
3. Student can then mark attendance


FILE STRUCTURE (NEW)
====================

students/
├── models.py                 # New role-based models
├── views.py                  # Student/Lecturer views
├── urls.py                   # New URL patterns
├── decorators.py            # Role-based decorators
├── admin.py                 # Admin configuration
└── migrations/              # Database migrations

templates/students/
├── register_student.html    # Student registration
├── register_lecturer.html   # Lecturer registration
├── login.html               # Login page
├── student_dashboard.html   # Student dashboard
├── lecturer_dashboard.html  # Lecturer dashboard
├── scan_qr.html            # QR scanning page
├── create_attendance_session.html
└── student_attendance_history.html


SECURITY FEATURES
=================

✓ Password hashing
✓ User authentication
✓ Session management
✓ CSRF protection
✓ QR token validation
✓ Role-based access control
✓ IP address logging
✓ Unique constraints
✓ Foreign key relationships


MIGRATION HISTORY
=================

Migration 0003 created:
✓ Department model
✓ Course model (with lecturer FK)
✓ StudentProfile model
✓ LecturerProfile model
✓ AttendanceSession model
✓ CourseEnrollment model
✓ Notification model
✗ Removed old Student, StudentRegistration, AttendanceAnalytics


DEFAULT ADMIN ACCOUNT
====================

Username: admin
Password: admin123
Email: admin@example.com

(Change these credentials immediately in production!)


NEXT STEPS
==========

1. ✓ Role models created
2. ✓ Database migrations applied
3. ✓ Decorators implemented
4. ✓ Views created
5. TODO: Create HTML templates for each role
6. TODO: Implement export functionality
7. TODO: Add more notifications
8. TODO: Create reports generation
9. TODO: Add analytics for lecturer
10. TODO: Mobile app for QR scanning
