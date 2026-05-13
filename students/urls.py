from django.urls import path
from . import views

urlpatterns = [
    # Home & Auth
    path('', views.index, name='index'),
    path('register/student/', views.register_student, name='register_student'),
    path('register/lecturer/', views.register_lecturer, name='register_lecturer'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Student URLs
    path('student/dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student/scan-qr/', views.scan_qr_code_page, name='scan_qr'),
    path('student/attendance-history/', views.student_attendance_history, name='student_attendance_history'),
    path('api/mark-attendance/<uuid:session_id>/', views.mark_attendance_by_qr, name='mark_attendance_by_qr'),

    # Lecturer URLs
    path('lecturer/dashboard/', views.lecturer_dashboard, name='lecturer_dashboard'),
    path('lecturer/create-session/', views.create_attendance_session, name='create_attendance_session'),
    path('lecturer/session/<uuid:session_id>/start/', views.start_session, name='start_session'),
    path('lecturer/session/<uuid:session_id>/end/', views.end_session, name='end_session'),
    path('lecturer/session/<uuid:session_id>/display-qr/', views.display_qr_code, name='display_qr_code'),
    path('lecturer/create-course/', views.create_course, name='create_course'),
    path('lecturer/edit-course/<uuid:course_id>/', views.edit_course, name='edit_course'),
    path('lecturer/delete-course/<uuid:course_id>/', views.delete_course, name='delete_course'),
    path('lecturer/create-section/', views.create_section, name='create_section'),
    path('lecturer/report/', views.lecturer_report, name='lecturer_report'),
    path('lecturer/export/', views.export_attendance_csv, name='export_attendance_csv'),
    path('lecturer/qr/', views.display_lecturer_qr, name='display_lecturer_qr'),
    path('lecturer/qr/refresh/', views.refresh_lecturer_qr, name='refresh_lecturer_qr'),

    path('student/scan-lecturer-qr/', views.scan_lecturer_qr, name='scan_lecturer_qr'),

    # API URLs
    path('api/mark-attendance/<uuid:session_id>/', views.mark_attendance_by_qr, name='mark_attendance_by_qr'),
    path('api/session/<uuid:session_id>/qr-token/', views.get_session_qr_token, name='get_session_qr_token'),
]
