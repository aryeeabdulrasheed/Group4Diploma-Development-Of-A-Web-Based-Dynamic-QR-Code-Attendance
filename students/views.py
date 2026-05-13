from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib import messages
from django.db.models import Q, Count, Case, When, Value, IntegerField
from django.utils import timezone
from datetime import datetime, timedelta
import csv
import random
from .models import (
    StudentProfile, LecturerProfile, Course, Department, AttendanceSession,
    Attendance, CourseEnrollment, LectureAttendanceSignIn, Notification
)
from .decorators import student_required, lecturer_required, admin_required
import json
from django.views.decorators.csrf import csrf_exempt


# ============================================================================
# AUTHENTICATION VIEWS
# ============================================================================

def register_student(request):
    """Student registration"""
    if request.method == 'POST':
        try:
            email = request.POST.get('email')
            password = request.POST.get('password')
            first_name = request.POST.get('first_name')
            last_name = request.POST.get('last_name')
            roll_number = request.POST.get('roll_number')
            department_id = request.POST.get('department')

            if User.objects.filter(username=email).exists():
                messages.error(request, 'Email already registered')
                return render(request, 'students/register_student.html')

            # Create user
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )

            # Create student profile
            department = Department.objects.get(id=department_id)
            student = StudentProfile.objects.create(
                user=user,
                roll_number=roll_number,
                department=department
            )

            # Generate QR code
            student.generate_qr_code()
            student.save()

            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')

        except Exception as e:
            messages.error(request, f'Registration failed: {str(e)}')
            return render(request, 'students/register_student.html')

    departments = Department.objects.all()
    return render(request, 'students/register_student.html', {'departments': departments})


def register_lecturer(request):
    """Lecturer registration"""
    if request.method == 'POST':
        try:
            email = request.POST.get('email')
            password = request.POST.get('password')
            first_name = request.POST.get('first_name')
            last_name = request.POST.get('last_name')
            employee_id = request.POST.get('employee_id')
            department_id = request.POST.get('department')

            if User.objects.filter(username=email).exists():
                messages.error(request, 'Email already registered')
                return render(request, 'students/register_lecturer.html')

            # Generate required LECT prefix employee ID
            employee_id = (employee_id or '').strip().upper()
            if employee_id == '':
                while True:
                    employee_id = f"LECT{random.randint(100000, 999999)}"
                    if not LecturerProfile.objects.filter(employee_id=employee_id).exists():
                        break
            elif not employee_id.startswith('LECT'):
                employee_id = f"LECT{employee_id}"

            # Create user
            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )

            # Create lecturer profile
            department = Department.objects.get(id=department_id)
            lecturer = LecturerProfile.objects.create(
                user=user,
                employee_id=employee_id,
                department=department,
                phone=request.POST.get('phone', '').strip(),
                office=request.POST.get('office', '').strip()
            )

            # Generate lecturer QR code immediately
            lecturer.generate_qr_code()
            lecturer.save()

            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')

        except Exception as e:
            messages.error(request, f'Registration failed: {str(e)}')
            return render(request, 'students/register_lecturer.html')

    departments = Department.objects.all()
    return render(request, 'students/register_lecturer.html', {'departments': departments})


def login_view(request):
    """User login"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(request, username=email, password=password)
        if user is not None:
            auth_login(request, user)

            # Redirect based on role (check lecturer first)
            if hasattr(user, 'lecturer_profile'):
                return redirect('lecturer_dashboard')
            elif hasattr(user, 'student_profile'):
                return redirect('student_dashboard')
            elif user.is_staff or user.is_superuser:
                return redirect('admin_dashboard')
            else:
                return redirect('index')
        else:
            messages.error(request, 'Invalid email or password')
            return render(request, 'students/login.html')

    return render(request, 'students/login.html')


def logout_view(request):
    """User logout"""
    auth_logout(request)
    messages.success(request, 'Logged out successfully')
    return redirect('login')


# ============================================================================
# STUDENT VIEWS
# ============================================================================

@student_required
def student_dashboard(request):
    """Student dashboard"""
    student = request.user.student_profile
    today = timezone.now().date()

    # Get enrollments
    enrollments = student.course_enrollments.filter(status='enrolled')

    # Get today's attendance
    today_attendance = student.attendance_records.filter(date=today)

    # Get attendance statistics
    total_attendance = student.attendance_records.count()
    present_count = student.attendance_records.filter(status='Present').count()
    attendance_percentage = (present_count / total_attendance * 100) if total_attendance > 0 else 0

    context = {
        'student': student,
        'enrollments': enrollments,
        'today_attendance': today_attendance,
        'total_attendance': total_attendance,
        'present_count': present_count,
        'attendance_percentage': attendance_percentage,
    }
    return render(request, 'students/student_dashboard.html', context)


@student_required
def scan_qr_code_page(request):
    """Page for student to scan QR code"""
    student = request.user.student_profile

    # Get all sessions for today (scheduled, active, or ended)
    # Prioritize active sessions, then scheduled
    today = timezone.now().date()
    sessions = AttendanceSession.objects.filter(date=today).order_by(
        Case(
            When(status='active', then=Value(0)),
            When(status='scheduled', then=Value(1)),
            When(status='ended', then=Value(2)),
            default=Value(3),
            output_field=IntegerField(),
        )
    )

    # Separate active and other sessions
    active_sessions = sessions.filter(status='active')
    all_sessions = sessions

    context = {
        'student': student,
        'active_sessions': active_sessions,
        'all_sessions': all_sessions,
    }
    return render(request, 'students/scan_qr.html', context)


def scan_lecturer_qr(request):
    """Student signs into attendance using lecturer QR code."""
    lecturer = None
    qr_token = None

    if request.method == 'POST':
        # For POST requests, get data from form
        lecturer_id_post = request.POST.get('lecturer_id')
        qr_token_post = request.POST.get('qr_token')
        if lecturer_id_post:
            try:
                lecturer = LecturerProfile.objects.get(id=lecturer_id_post)
                qr_token = qr_token_post
            except LecturerProfile.DoesNotExist:
                lecturer = None
        elif qr_token_post:
            # Re-validate token for POST
            qr_token = qr_token_post
            for lect in LecturerProfile.objects.all():
                if lect.is_qr_valid(qr_token_post):
                    lecturer = lect
                    break
    else:
        # For GET requests, get data from URL parameters
        lecturer_id = request.GET.get('lecturer')
        qr_token = request.GET.get('token')

        if lecturer_id:
            try:
                lecturer = LecturerProfile.objects.get(id=lecturer_id)
            except LecturerProfile.DoesNotExist:
                lecturer = None

        # For token-only mode, try to find lecturer by matching current token
        if not lecturer and qr_token:
            # Check all lecturers to see if any have a valid token matching
            for lect in LecturerProfile.objects.all():
                if lect.is_qr_valid(qr_token):
                    lecturer = lect
                    break

    # Validate lecturer and token for GET only; POST uses prior state from form and must include the hidden values.
    if request.method == 'GET':
        if not lecturer or not qr_token or not lecturer.is_qr_valid(qr_token):
            return render(request, 'students/scan_lecturer_qr.html', {
                'error': 'Invalid or expired lecturer QR code. Please scan again.'
            })

    if not lecturer or not qr_token:
        return render(request, 'students/scan_lecturer_qr.html', {
            'error': 'Invalid lecture identification; please rescan the QR code.'
        })

    courses = lecturer.courses.all()

    if request.method == 'POST':
        student_name = request.POST.get('student_name', '').strip()
        student_index = request.POST.get('student_index', '').strip()
        course_id = request.POST.get('course')

        if not student_name or not student_index or not course_id:
            messages.error(request, 'Please enter your name, index number, and course.')
        else:
            try:
                course = courses.get(id=course_id)
                LectureAttendanceSignIn.objects.create(
                    lecturer=lecturer,
                    course=course,
                    student_name=student_name,
                    student_index=student_index,
                    qr_token=qr_token,
                )
                messages.success(request, 'Attendance sign-in successful. Thank you!')
                return redirect('student_dashboard')
            except Course.DoesNotExist:
                messages.error(request, 'Selected course is invalid.')

    return render(request, 'students/scan_lecturer_qr.html', {
        'lecturer': lecturer,
        'courses': courses,
        'qr_token': qr_token,
        'lecturer_id': lecturer.id,
        'student_name': request.POST.get('student_name', ''),
        'student_index': request.POST.get('student_index', ''),
    })


@csrf_exempt
def mark_attendance_by_qr(request, session_id):
    """API endpoint for marking attendance via QR scan"""
    if request.method == 'POST':
        try:
            student = request.user.student_profile
            session = get_object_or_404(AttendanceSession, id=session_id, status='active')
            data = json.loads(request.body)
            qr_token = data.get('token', '')

            # Validate QR token (try both student token and session token)
            is_valid = student.is_qr_valid(qr_token) or session.is_qr_token_valid(qr_token)

            if not is_valid:
                return JsonResponse({'success': False, 'message': 'Invalid or expired QR code'}, status=400)

            today = timezone.now().date()

            # Check if already marked for this session
            existing = Attendance.objects.filter(
                student=student,
                session=session,
                date=today
            ).first()

            if existing:
                return JsonResponse({
                    'success': False,
                    'message': f'Already marked as {existing.status} for this session'
                }, status=400)

            # Create attendance record
            now = timezone.now()
            attendance = Attendance.objects.create(
                student=student,
                course=session.course,
                session=session,
                date=today,
                time=now.time(),
                timestamp=now,
                status='Present',
                qr_token_used=qr_token
            )

            # Create notification
            Notification.objects.create(
                recipient=student.user,
                notification_type='attendance_marked',
                title='Attendance Marked',
                message=f'Your attendance for {session.course.name} has been marked as Present.'
            )

            return JsonResponse({
                'success': True,
                'message': f'Attendance marked for {session.course.name}',
                'timestamp': attendance.timestamp.isoformat()
            })

        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=500)

    return JsonResponse({'success': False, 'message': 'Method not allowed'}, status=405)


@lecturer_required
def display_qr_code(request, session_id):
    """Display QR code for students to scan during attendance session"""
    session = get_object_or_404(AttendanceSession, id=session_id)

    if session.lecturer != request.user.lecturer_profile:
        return HttpResponse('Unauthorized', status=403)

    if session.status != 'active':
        messages.warning(request, 'This session is not active')
        return redirect('lecturer_dashboard')

    context = {
        'session': session,
        'refresh_interval': session.qr_refresh_interval,
    }
    return render(request, 'students/display_qr_code.html', context)


@csrf_exempt
def get_session_qr_token(request, session_id):
    """API endpoint to get current QR token for a session"""
    try:
        session = get_object_or_404(AttendanceSession, id=session_id, status='active')
        token = session.get_current_qr_token()

        return JsonResponse({
            'success': True,
            'token': token,
            'refresh_interval': session.qr_refresh_interval,
            'marked': session.marked_students(),
            'total': session.total_students(),
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


@student_required
def student_attendance_history(request):
    """View student attendance history"""
    student = request.user.student_profile
    course_filter = request.GET.get('course', '')

    attendance_records = student.attendance_records.all()

    if course_filter:
        attendance_records = attendance_records.filter(course_id=course_filter)

    context = {
        'student': student,
        'attendance_records': attendance_records,
        'courses': student.course_enrollments.filter(status='enrolled').values_list('course', flat=True),
        'selected_course': course_filter,
    }
    return render(request, 'students/student_attendance_history.html', context)


# ============================================================================
# LECTURER VIEWS
# ============================================================================

@lecturer_required
def lecturer_dashboard(request):
    """Lecturer dashboard"""
    lecturer = request.user.lecturer_profile
    today = timezone.now().date()

    # Get courses and sections
    courses = lecturer.courses.all()
    sections = lecturer.sections.all()

    # Get today's sessions
    today_sessions = lecturer.sessions.filter(date=today)

    # Get statistics
    total_sessions = lecturer.sessions.count()
    active_sessions = lecturer.sessions.filter(status='active').count()
    sign_ins = lecturer.sign_ins.select_related('course').all()[:25]

    context = {
        'lecturer': lecturer,
        'courses': courses,
        'sections': sections,
        'today_sessions': today_sessions,
        'total_sessions': total_sessions,
        'active_sessions': active_sessions,
        'sign_ins': sign_ins,
    }
    return render(request, 'students/lecturer_dashboard.html', context)


@lecturer_required
def create_section(request):
    lecturer = request.user.lecturer_profile

    if request.method == 'POST':
        code = request.POST.get('code', '').strip().upper()
        name = request.POST.get('name', '').strip()
        course_id = request.POST.get('course')

        if not code or not name or not course_id:
            messages.error(request, 'Section code, name and course are required.')
        else:
            try:
                course = Course.objects.get(id=course_id, lecturer=lecturer)
                if Section.objects.filter(course=course, code=code).exists():
                    messages.error(request, 'Section with this code already exists for the course.')
                else:
                    Section.objects.create(course=course, lecturer=lecturer, code=code, name=name)
                    messages.success(request, f'Section "{name}" created successfully')
                    return redirect('lecturer_dashboard')
            except Course.DoesNotExist:
                messages.error(request, 'Invalid course selected.')

    courses = lecturer.courses.all()
    return render(request, 'students/create_section.html', {'courses': courses})


@lecturer_required
def lecturer_report(request):
    lecturer = request.user.lecturer_profile
    course_id = request.GET.get('course')
    sessions = AttendanceSession.objects.filter(lecturer=lecturer)

    if course_id:
        sessions = sessions.filter(course_id=course_id)

    context = {
        'lecturer': lecturer,
        'sessions': sessions.order_by('-date'),
        'courses': lecturer.courses.all(),
        'selected_course': course_id,
    }
    return render(request, 'students/lecturer_report.html', context)


@lecturer_required
def export_attendance_csv(request):
    lecturer = request.user.lecturer_profile
    courses = lecturer.courses.all()
    attendance = Attendance.objects.filter(course__in=courses).select_related('student', 'course', 'session')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="lecturer_attendance_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Course', 'Session', 'Student', 'Date', 'Time', 'Status', 'QR Token Used'])

    for record in attendance:
        writer.writerow([
            record.course.code if record.course else '',
            record.session.id if record.session else '',
            f'{record.student.user.first_name} {record.student.user.last_name}',
            record.date,
            record.time,
            record.status,
            record.qr_token_used
        ])

    return response


@lecturer_required
def display_lecturer_qr(request):
    lecturer = request.user.lecturer_profile
    if not lecturer.qr_code or not lecturer.qr_token:
        lecturer.generate_qr_code()
    # Keep same token for non-expiring behavior until manual refresh.
    lecturer.save()

    return render(request, 'students/display_lecturer_qr.html', {'lecturer': lecturer})


@lecturer_required
def refresh_lecturer_qr(request):
    lecturer = request.user.lecturer_profile
    lecturer.generate_qr_code()
    lecturer.save()
    messages.success(request, 'QR code refreshed successfully.')
    return redirect('display_lecturer_qr')


@lecturer_required
def create_attendance_session(request):
    """Create a new attendance session"""
    lecturer = request.user.lecturer_profile

    if request.method == 'POST':
        course_id = request.POST.get('course')
        date = request.POST.get('date')
        start_time = request.POST.get('start_time')
        qr_interval = request.POST.get('qr_refresh_interval', 20)

        try:
            course = Course.objects.get(id=course_id, lecturer=lecturer)
            session = AttendanceSession.objects.create(
                course=course,
                lecturer=lecturer,
                date=date,
                start_time=start_time,
                status='scheduled',
                qr_refresh_interval=int(qr_interval)
            )

            messages.success(request, 'Attendance session created successfully')
            return redirect('lecturer_dashboard')
        except Exception as e:
            messages.error(request, f'Failed to create session: {str(e)}')

    courses = lecturer.courses.all()
    return render(request, 'students/create_attendance_session.html', {'courses': courses})


@lecturer_required
def start_session(request, session_id):
    """Start an attendance session"""
    session = get_object_or_404(AttendanceSession, id=session_id)

    if session.lecturer != request.user.lecturer_profile:
        return HttpResponse('Unauthorized', status=403)

    if session.status == 'scheduled':
        session.status = 'active'
        session.save()
        messages.success(request, f'Attendance session started for {session.course.code}')
    else:
        messages.warning(request, f'Session status is {session.status}, cannot start')

    return redirect('lecturer_dashboard')


@lecturer_required
def end_session(request, session_id):
    """End an attendance session"""
    session = get_object_or_404(AttendanceSession, id=session_id)

    if session.lecturer != request.user.lecturer_profile:
        return HttpResponse('Unauthorized', status=403)

    if session.status == 'active':
        session.status = 'ended'
        session.save()
        messages.success(request, f'Attendance session ended for {session.course.code}')
    else:
        messages.warning(request, f'Session status is {session.status}, cannot end')

    return redirect('lecturer_dashboard')


@lecturer_required
def create_course(request):
    """Create a new course"""
    lecturer = request.user.lecturer_profile

    if request.method == 'POST':
        try:
            code = request.POST.get('code').strip().upper()
            name = request.POST.get('name').strip()
            description = request.POST.get('description', '').strip()
            department_id = request.POST.get('department')
            credits = request.POST.get('credits', 3)
            max_students = request.POST.get('max_students', 50)

            # Check if course code already exists
            if Course.objects.filter(code=code).exists():
                messages.error(request, f'Course code "{code}" already exists')
                return render(request, 'students/create_course.html', {
                    'departments': Department.objects.all()
                })

            # Create course
            department = Department.objects.get(id=department_id)
            course = Course.objects.create(
                code=code,
                name=name,
                description=description,
                department=department,
                lecturer=lecturer,
                credits=int(credits),
                max_students=int(max_students)
            )

            messages.success(request, f'Course "{code}" created successfully!')
            return redirect('lecturer_dashboard')

        except Department.DoesNotExist:
            messages.error(request, 'Invalid department selected')
        except Exception as e:
            messages.error(request, f'Error creating course: {str(e)}')

    departments = Department.objects.all()
    context = {'departments': departments}
    return render(request, 'students/create_course.html', context)


@lecturer_required
def edit_course(request, course_id):
    """Edit an existing course"""
    course = get_object_or_404(Course, id=course_id)
    lecturer = request.user.lecturer_profile

    # Check if course belongs to this lecturer
    if course.lecturer != lecturer:
        messages.error(request, 'You can only edit your own courses')
        return redirect('lecturer_dashboard')

    if request.method == 'POST':
        try:
            course.name = request.POST.get('name', course.name).strip()
            course.description = request.POST.get('description', '').strip()
            course.credits = int(request.POST.get('credits', course.credits))
            course.max_students = int(request.POST.get('max_students', course.max_students))
            course.save()

            messages.success(request, f'Course "{course.code}" updated successfully!')
            return redirect('lecturer_dashboard')

        except Exception as e:
            messages.error(request, f'Error updating course: {str(e)}')

    departments = Department.objects.all()
    context = {
        'course': course,
        'departments': departments,
        'is_edit': True
    }
    return render(request, 'students/create_course.html', context)


@lecturer_required
def delete_course(request, course_id):
    """Delete a course"""
    course = get_object_or_404(Course, id=course_id)
    lecturer = request.user.lecturer_profile

    # Check if course belongs to this lecturer
    if course.lecturer != lecturer:
        messages.error(request, 'You can only delete your own courses')
        return redirect('lecturer_dashboard')

    if request.method == 'POST':
        course_code = course.code
        course.delete()
        messages.success(request, f'Course "{course_code}" deleted successfully!')
        return redirect('lecturer_dashboard')

    context = {'course': course}
    return render(request, 'students/delete_course.html', context)


def download_qr_code(request, student_id):
    """Download QR code for a student"""
    student = get_object_or_404(StudentProfile, id=student_id)
    if student.qr_code:
        response = HttpResponse(student.qr_code.read(), content_type="image/png")
        response['Content-Disposition'] = f'attachment; filename="{student.roll_number}_qrcode.png"'
        return response
    return HttpResponse("QR Code not found", status=404)


def index(request):
    """Home page"""
    if request.user.is_authenticated:
        if hasattr(request.user, 'lecturer_profile'):
            return redirect('lecturer_dashboard')
        elif hasattr(request.user, 'student_profile'):
            return redirect('student_dashboard')
    return render(request, 'students/index.html')
