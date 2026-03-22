import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bizbill.settings')
django.setup()

from django.contrib.auth.models import User

username = 'admin'
password = 'admin123'
email = 'admin@example.com'

if User.objects.filter(username=username).exists():
    User.objects.filter(username=username).delete()
    print(f'Deleted existing user: {username}')

User.objects.create_superuser(username, email, password)
print(f'Superuser created: {username} / {password}')
```

**Update `Procfile`:**
```
web: python manage.py migrate && python manage.py collectstatic --noinput && python create_super.py && gunicorn bizbill.wsgi --log-file -