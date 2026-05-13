import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_management.settings')
django.setup()

from django.contrib.auth.models import User
from students.models import StudentProfile, LecturerProfile

# Remove old broken users (those without profiles)
old_users = [
    'maxwellmensah2007@gmail.com',
    'maxwellmensah201@gmail.com'
]

for email in old_users:
    try:
        user = User.objects.get(username=email)
        user.delete()
        print(f"DELETED: {email}")
    except User.DoesNotExist:
        pass

print("\nCleaned up database.")
print("\nCurrent valid users:")
for user in User.objects.exclude(username='admin'):
    has_student = hasattr(user, 'student_profile')
    has_lecturer = hasattr(user, 'lecturer_profile')
    role = "STUDENT" if has_student else ("LECTURER" if has_lecturer else "UNKNOWN")
    print(f"  - {user.username}: {role}")
