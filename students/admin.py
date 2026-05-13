from django.contrib import admin
from .models import (
    Department, Course, StudentProfile, LecturerProfile,
    AttendanceSession, Attendance, CourseEnrollment, Notification
)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'created_at']
    search_fields = ['name', 'code']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'department', 'lecturer', 'credits']
    list_filter = ['department', 'lecturer']
    search_fields = ['code', 'name']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['roll_number', 'user', 'department', 'is_active', 'enrollment_date']
    list_filter = ['department', 'is_active', 'enrollment_date']
    search_fields = ['roll_number', 'user__first_name', 'user__email']
    readonly_fields = ['id', 'qr_code', 'qr_token', 'created_at', 'updated_at']

    def save_model(self, request, obj, form, change):
        if not change:
            obj.generate_qr_code()
        super().save_model(request, obj, form, change)


@admin.register(LecturerProfile)
class LecturerProfileAdmin(admin.ModelAdmin):
    list_display = ['employee_id', 'user', 'department', 'is_active']
    list_filter = ['department', 'is_active']
    search_fields = ['employee_id', 'user__first_name', 'user__email']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    list_display = ['course', 'date', 'start_time', 'status', 'lecturer']
    list_filter = ['date', 'status', 'course__department']
    search_fields = ['course__code', 'course__name']
    readonly_fields = ['id', 'created_at', 'updated_at']

    fieldsets = (
        ('Session Information', {
            'fields': ('course', 'lecturer', 'date', 'start_time', 'end_time', 'status')
        }),
        ('Configuration', {
            'fields': ('qr_refresh_interval',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'date', 'status', 'timestamp']
    list_filter = ['date', 'status', 'course__department']
    search_fields = ['student__roll_number', 'student__user__first_name']
    readonly_fields = ['timestamp', 'created_at', 'qr_token_used', 'id']

    fieldsets = (
        ('Attendance Record', {
            'fields': ('student', 'course', 'session', 'date', 'time', 'status')
        }),
        ('Additional Information', {
            'fields': ('notes', 'user_ip', 'qr_token_used')
        }),
        ('Timestamps', {
            'fields': ('timestamp', 'created_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CourseEnrollment)
class CourseEnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'course', 'status', 'enrollment_date']
    list_filter = ['status', 'enrollment_date', 'course__department']
    search_fields = ['student__roll_number', 'course__code']
    readonly_fields = ['id', 'enrollment_date', 'created_at', 'updated_at']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['recipient', 'notification_type', 'title', 'is_read', 'created_at']
    list_filter = ['notification_type', 'is_read', 'created_at']
    search_fields = ['recipient__first_name', 'title']
    readonly_fields = ['id', 'created_at']

    def has_add_permission(self, request):
        return False  # Notifications are created programmatically
