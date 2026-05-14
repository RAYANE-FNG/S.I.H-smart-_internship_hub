from django.contrib.auth import authenticate
user = authenticate(username='alice', password='password')
print(f"Alice auth: {user}")
user = authenticate(username='admin', password='admin')
print(f"Admin auth: {user}")
