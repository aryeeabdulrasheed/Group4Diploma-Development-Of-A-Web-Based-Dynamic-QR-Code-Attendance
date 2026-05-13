from functools import wraps
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages


def student_required(view_func):
    """Decorator to check if user is a student"""
    @wraps(view_func)
    @login_required(login_url='login')
    def wrapper(request, *args, **kwargs):
        if hasattr(request.user, 'student_profile') and request.user.student_profile.is_active:
            return view_func(request, *args, **kwargs)
        else:
            messages.error(request, 'You must be a student to access this page.')
            return redirect('login')
    return wrapper


def lecturer_required(view_func):
    """Decorator to check if user is a lecturer"""
    @wraps(view_func)
    @login_required(login_url='login')
    def wrapper(request, *args, **kwargs):
        if hasattr(request.user, 'lecturer_profile') and request.user.lecturer_profile.is_active:
            return view_func(request, *args, **kwargs)
        else:
            messages.error(request, 'You must be a lecturer to access this page.')
            return redirect('login')
    return wrapper


def admin_required(view_func):
    """Decorator to check if user is an admin"""
    @wraps(view_func)
    @login_required(login_url='login')
    def wrapper(request, *args, **kwargs):
        if request.user.is_staff or request.user.is_superuser:
            return view_func(request, *args, **kwargs)
        else:
            messages.error(request, 'You must be an admin to access this page.')
            return redirect('login')
    return wrapper


def student_or_lecturer_required(view_func):
    """Decorator to check if user is a student or lecturer"""
    @wraps(view_func)
    @login_required(login_url='login')
    def wrapper(request, *args, **kwargs):
        is_student = hasattr(request.user, 'student_profile') and request.user.student_profile.is_active
        is_lecturer = hasattr(request.user, 'lecturer_profile') and request.user.lecturer_profile.is_active

        if is_student or is_lecturer:
            return view_func(request, *args, **kwargs)
        else:
            messages.error(request, 'You must be a student or lecturer to access this page.')
            return redirect('login')
    return wrapper
