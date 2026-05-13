import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_management.settings')
django.setup()

from django.urls import reverse, resolve

urls_to_test = ['index', 'login', 'student_dashboard', 'lecturer_dashboard', 'scan_qr', 'register_student', 'register_lecturer']

print('URL REVERSE TESTS:')
print('=' * 60)
for url_name in urls_to_test:
    try:
        url = reverse(url_name)
        print(f'OK {url_name:30} -> {url}')
    except Exception as e:
        print(f'FAIL {url_name:30} -> {str(e)[:40]}')

print('\n')
print('ROUTE RESOLUTION TEST:')
print('=' * 60)
routes_to_test = ['/', '/login/', '/register/student/', '/student/dashboard/', '/lecturer/dashboard/', '/student/scan-qr/']

for route in routes_to_test:
    try:
        match = resolve(route)
        print(f'OK {route:30} -> {match.view_name}')
    except Exception as e:
        print(f'FAIL {route:30} -> NOT FOUND')
