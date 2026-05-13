from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
import qrcode
from io import BytesIO
from django.core.files import File
from PIL import Image
import uuid
import hashlib
from datetime import datetime, timedelta


# ============================================================================
# ROLE AND DEPARTMENT MODELS
# ============================================================================

class Department(models.Model):
    """Department model for organizing courses"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"


class Course(models.Model):
    """Course model for managing courses"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='courses')
    lecturer = models.ForeignKey('LecturerProfile', on_delete=models.SET_NULL, null=True, related_name='courses')
    credits = models.IntegerField(default=3, null=True, blank=True)
    max_students = models.IntegerField(default=50, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f"{self.code} - {self.name}"

    def student_count(self):
        return self.enrollments.filter(status='enrolled').count()


class Section(models.Model):
    """Section model to group course offerings."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='sections')
    lecturer = models.ForeignKey('LecturerProfile', on_delete=models.CASCADE, related_name='sections')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=30)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('course', 'code')
        ordering = ['course', 'name']

    def __str__(self):
        return f"{self.course.code} - {self.name} ({self.code})"


class StudentProfile(models.Model):
    """Extended student profile with role information"""
    GENDER_CHOICES = [('M', 'Male'), ('F', 'Female'), ('O', 'Other')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    roll_number = models.CharField(max_length=50, unique=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='students')
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, default='M')
    date_of_birth = models.DateField(null=True, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    enrollment_date = models.DateField(default=timezone.now)
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True, null=True)
    qr_token = models.CharField(max_length=255, unique=True, null=True, blank=True)
    qr_refresh_time = models.IntegerField(default=20)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['roll_number']

    def __str__(self):
        return f"{self.roll_number} - {self.user.first_name}"

    def generate_qr_code(self):
        """Generate QR code with dynamic token"""
        current_time = datetime.now()
        time_window = int(current_time.timestamp() / self.qr_refresh_time)
        token = hashlib.sha256(f"{self.id}{time_window}".encode()).hexdigest()[:20]
        self.qr_token = token

        qr_data = f"STUDENT_ID:{self.id}\nROLL:{self.roll_number}\nNAME:{self.user.first_name}\nTOKEN:{token}"
        qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=4)
        qr.add_data(qr_data)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        file_name = f"qr_{self.roll_number}.png"
        file_path = BytesIO()
        img.save(file_path, 'PNG')
        file_path.seek(0)
        self.qr_code.save(file_name, File(file_path), save=False)

    def get_current_qr_token(self):
        current_time = datetime.now()
        time_window = int(current_time.timestamp() / self.qr_refresh_time)
        token = hashlib.sha256(f"{self.id}{time_window}".encode()).hexdigest()[:20]
        return token

    def is_qr_valid(self, token):
        current_time = datetime.now()
        current_window = int(current_time.timestamp() / self.qr_refresh_time)
        for window in [current_window, current_window - 1]:
            valid_token = hashlib.sha256(f"{self.id}{window}".encode()).hexdigest()[:20]
            if token == valid_token:
                return True
        return False


class LecturerProfile(models.Model):
    """Lecturer profile with role information"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='lecturer_profile')
    employee_id = models.CharField(max_length=50, unique=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='lecturers')
    phone = models.CharField(max_length=20, blank=True)
    office = models.CharField(max_length=100, blank=True)
    qualification = models.CharField(max_length=100, blank=True)
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True, null=True)
    qr_token = models.CharField(max_length=255, unique=True, null=True, blank=True)
    qr_refresh_time = models.IntegerField(default=20)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['employee_id']

    def __str__(self):
        return f"Dr. {self.user.first_name} ({self.employee_id})"

    def generate_qr_code(self):
        """Generate stable QR code token for this lecturer (no expiry)."""
        # If already has a token, keep it (persist token until explicit refresh)
        if not self.qr_token:
            self.qr_token = uuid.uuid4().hex[:20]

        qr_data = (
            f"LECTURER_ID:{self.id}\n"
            f"EMPLOYEE_ID:{self.employee_id}\n"
            f"NAME:{self.user.first_name} {self.user.last_name}\n"
            f"TOKEN:{self.qr_token}"
        )

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4
        )
        qr.add_data(qr_data)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        file_name = f"lecturer_qr_{self.employee_id}.png"
        file_path = BytesIO()
        img.save(file_path, 'PNG')
        file_path.seek(0)
        self.qr_code.save(file_name, File(file_path), save=False)

    def get_current_qr_token(self):
        return self.qr_token

    def is_qr_valid(self, token):
        return token and self.qr_token and token == self.qr_token


class LectureAttendanceSignIn(models.Model):
    """Track student sign-ins via lecturer QR scan."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lecturer = models.ForeignKey('LecturerProfile', on_delete=models.CASCADE, related_name='sign_ins')
    course = models.ForeignKey(Course, on_delete=models.SET_NULL, null=True, related_name='sign_ins')
    student_name = models.CharField(max_length=150)
    student_index = models.CharField(max_length=50)
    qr_token = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student_name} ({self.student_index})"


# ============================================================================
# ATTENDANCE SESSION MODEL (for lecturer control)
# ============================================================================

class AttendanceSession(models.Model):
    """Manages attendance sessions started by lecturers"""
    SESSION_STATUS = [
        ('scheduled', 'Scheduled'),
        ('active', 'Active'),
        ('ended', 'Ended'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='attendance_sessions')
    lecturer = models.ForeignKey(LecturerProfile, on_delete=models.CASCADE, related_name='sessions')
    date = models.DateField(default=timezone.now)
    start_time = models.TimeField()
    end_time = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=SESSION_STATUS, default='scheduled')
    qr_refresh_interval = models.IntegerField(default=20, help_text="QR refresh time in seconds")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date', '-start_time']

    def __str__(self):
        return f"{self.course.code} - {self.date} ({self.status})"

    def total_students(self):
        return self.course.enrollments.filter(status='enrolled').count()

    def marked_students(self):
        return self.attendance_records.filter(status='Present').count()

    def attendance_percentage(self):
        total = self.total_students()
        if total == 0:
            return 0
        marked = self.marked_students()
        return (marked / total) * 100

    def get_current_qr_token(self):
        """Generate session QR token (updates every refresh interval)"""
        current_time = datetime.now()
        time_window = int(current_time.timestamp() / self.qr_refresh_interval)
        token = hashlib.sha256(f"{self.id}{time_window}".encode()).hexdigest()[:20]
        return token

    def is_qr_token_valid(self, token):
        """Validate QR token (accepts current and previous window)"""
        current_time = datetime.now()
        current_window = int(current_time.timestamp() / self.qr_refresh_interval)
        for window in [current_window, current_window - 1]:
            valid_token = hashlib.sha256(f"{self.id}{window}".encode()).hexdigest()[:20]
            if token == valid_token:
                return True
        return False


# ============================================================================
# ATTENDANCE MODELS
# ============================================================================

class Attendance(models.Model):
    """Attendance record for students"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='attendance_records')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='attendance_records', null=True, blank=True)
    session = models.ForeignKey(AttendanceSession, on_delete=models.CASCADE, null=True, blank=True, related_name='attendance_records')
    date = models.DateField()
    time = models.TimeField()
    timestamp = models.DateTimeField(default=timezone.now)
    status = models.CharField(max_length=10, choices=[('Present', 'Present'), ('Absent', 'Absent'), ('Late', 'Late')], default='Present')
    notes = models.TextField(blank=True)
    qr_token_used = models.CharField(max_length=255, blank=True)
    user_ip = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-time']
        unique_together = ['student', 'date', 'course']
        indexes = [
            models.Index(fields=['date', 'status']),
            models.Index(fields=['student', 'timestamp']),
        ]

    def __str__(self):
        return f"{self.student.user.first_name} - {self.date} - {self.status}"


# ============================================================================
# COURSE ENROLLMENT MODEL
# ============================================================================

class CourseEnrollment(models.Model):
    """Track student enrollment in courses"""
    ENROLLMENT_STATUS = [
        ('enrolled', 'Enrolled'),
        ('completed', 'Completed'),
        ('dropped', 'Dropped'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='course_enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrollment_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=ENROLLMENT_STATUS, default='enrolled')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['student', 'course']
        ordering = ['-enrollment_date']

    def __str__(self):
        return f"{self.student.roll_number} - {self.course.code}"

    def get_attendance_percentage(self):
        """Calculate attendance percentage for this course"""
        total = self.student.attendance_records.filter(course=self.course).count()
        if total == 0:
            return 0
        present = self.student.attendance_records.filter(course=self.course, status='Present').count()
        return (present / total) * 100


# ============================================================================
# NOTIFICATION MODEL
# ============================================================================

class Notification(models.Model):
    """Notifications for students and lecturers"""
    NOTIFICATION_TYPES = [
        ('attendance_marked', 'Attendance Marked'),
        ('session_started', 'Session Started'),
        ('session_ended', 'Session Ended'),
        ('low_attendance', 'Low Attendance Alert'),
        ('course_enrolled', 'Course Enrolled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    related_attendance = models.ForeignKey(Attendance, on_delete=models.CASCADE, null=True, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.notification_type} - {self.title}"
