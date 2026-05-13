# Student Management System with QR Code

A fullstack Django application for managing students with QR code generation and attendance tracking.

## Features

- ✅ Generate unique QR codes for each student
- ✅ Mark attendance for students
- ✅ Track attendance history and statistics
- ✅ Student CRUD operations (Create, Read, Update, Delete)
- ✅ Search students by name, roll number, or email
- ✅ Attendance reports by date
- ✅ Beautiful responsive interface
- ✅ Admin panel for management

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup Database

Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Create Admin User

```bash
python manage.py createsuperuser
```

### 4. Run Development Server

```bash
python manage.py runserver
```

The application will be available at `http://localhost:8000`

## Usage

### Main Routes

- **Dashboard**: `http://localhost:8000/` - Overview of students and today's attendance
- **Students**: `http://localhost:8000/students/` - List all students
- **Add Student**: `http://localhost:8000/students/create/` - Create new student
- **Student Details**: `http://localhost:8000/students/<student-id>/` - View student details and QR code
- **Mark Attendance**: `http://localhost:8000/students/<student-id>/attendance/` - Mark attendance
- **Attendance Report**: `http://localhost:8000/attendance/report/` - View attendance by date
- **Admin Panel**: `http://localhost:8000/admin/` - Django admin

### QR Codes

- Each student gets a unique QR code on creation
- QR codes contain: Student ID, Roll Number, Name, and Email
- Download QR codes from student details page
- Use any QR code scanner to extract student information and mark attendance

## Project Structure

```
.
├── manage.py                          # Django management script
├── requirements.txt                   # Python dependencies
├── db.sqlite3                        # SQLite database (auto-created)
├── student_management/               # Main project app
│   ├── settings.py                  # Django settings
│   ├── urls.py                      # URL routing
│   └── wsgi.py                      # WSGI config
├── students/                         # Django app for student management
│   ├── models.py                    # Database models (Student, Attendance)
│   ├── views.py                     # Views and business logic
│   ├── urls.py                      # App URL routing
│   ├── admin.py                     # Django admin configuration
│   └── migrations/                  # Database migrations
├── templates/
│   ├── base.html                    # Base template with styling
│   └── students/
│       ├── index.html               # Dashboard
│       ├── student_list.html        # Student list
│       ├── student_form.html        # Create/Edit student
│       ├── student_detail.html      # Student details + attendance
│       ├── student_confirm_delete.html  # Delete confirmation
│       ├── mark_attendance.html     # Mark attendance form
│       ├── attendance_marked.html   # Attendance confirmation
│       └── attendance_report.html   # Attendance report
└── media/                           # QR codes stored here
    └── qr_codes/
```

## Database Models

### Student
- UUID (Primary Key)
- Roll Number (Unique)
- Name
- Email (Unique)
- Phone
- Gender
- Date of Birth
- Address
- Enrollment Date
- QR Code Image
- Created/Updated Timestamps

### Attendance
- ID (Primary Key)
- Student (Foreign Key)
- Date
- Time
- Status (Present/Absent)
- Notes
- Created Timestamp

## Technologies Used

- **Backend**: Django 4.2.11
- **Database**: SQLite3
- **QR Code**: qrcode library
- **Image Processing**: Pillow
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Python**: 3.8+

## Admin Credentials

Create an admin account with:
```bash
python manage.py createsuperuser
```

Then access admin at: `http://localhost:8000/admin/`

## Notes

- QR codes are automatically generated when a student is created
- Attendance can only be marked once per student per day
- Admin can manage both students and attendance records
- All dates/times use system timezone (UTC default)

## Future Enhancements

- QR code scanning with webcam
- Bulk attendance import from CSV
- Email notifications for attendance
- Graduation/Suspension status tracking
- Multi-class support
- Percentage-based filters for attendance reports
- Export attendance as PDF/Excel

## License

This project is open source and available for educational purposes.



# EXAMPLE