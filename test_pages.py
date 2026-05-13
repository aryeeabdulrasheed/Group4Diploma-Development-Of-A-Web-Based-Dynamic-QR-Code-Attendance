import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_management.settings')
django.setup()

from django.test import Client
from django.contrib.auth.models import User

client = Client()

print("TESTING PAGES:")
print("=" * 60)

# Test homepage
print("\n1. Testing homepage: GET /")
response = client.get('/')
print(f"   Status: {response.status_code}")
if response.status_code != 200:
    print(f"   Error content: {str(response.content)[:200]}")

# Test login page
print("\n2. Testing login page: GET /login/")
response = client.get('/login/')
print(f"   Status: {response.status_code}")
if response.status_code != 200:
    print(f"   Error: {str(response.content)[:200]}")

# Test register student
print("\n3. Testing register student: GET /register/student/")
response = client.get('/register/student/')
print(f"   Status: {response.status_code}")
if response.status_code != 200:
    print(f"   Error: {str(response.content)[:200]}")

# Test register lecturer
print("\n4. Testing register lecturer: GET /register/lecturer/")
response = client.get('/register/lecturer/')
print(f"   Status: {response.status_code}")
if response.status_code != 200:
    print(f"   Error: {str(response.content)[:200]}")

# Test dashboard (should require login)
print("\n5. Testing student dashboard (requires login): GET /student/dashboard/")
response = client.get('/student/dashboard/')
print(f"   Status: {response.status_code} (should be 302 redirect to login)")

# Login and test
print("\n6. Testing LOGIN flow:")
user = User.objects.filter(username='student01@test.com').first()
if user:
    logged_in = client.login(username='student01@test.com', password='password123')
    print(f"   Login result: {logged_in}")

    response = client.get('/student/dashboard/')
    print(f"   Dashboard status after login: {response.status_code}")
else:
    print("   No test student found")

print("\n" + "=" * 60)
print("If all status codes are 200 or 302, pages are working.")
