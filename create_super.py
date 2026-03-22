import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bizbill.settings')
django.setup()

from django.contrib.auth.models import User

try:
    User.objects.filter(username='admin').delete()
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    raise Exception('SUCCESS: Superuser admin/admin123 created!')
except Exception as e:
    raise Exception(str(e))
```
