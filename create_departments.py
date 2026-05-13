import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_management.settings')
django.setup()

from students.models import Department

# Create departments
departments_data = [
    {'name': 'Computer Science', 'code': 'CS', 'description': 'Computer Science and Engineering'},
    {'name': 'Business Administration', 'code': 'BA', 'description': 'Business and Management'},
    {'name': 'Engineering', 'code': 'ENG', 'description': 'Engineering and Technology'},
    {'name': 'Arts and Sciences', 'code': 'AS', 'description': 'Liberal Arts and Sciences'},
]

for data in departments_data:
    dept, created = Department.objects.get_or_create(
        code=data['code'],
        defaults={'name': data['name'], 'description': data['description']}
    )
    status = "CREATED" if created else "EXISTS"
    print(f"[{status}] {dept.name} ({dept.code})")

print(f"\nTotal departments: {Department.objects.count()}")
