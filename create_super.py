import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bizbill.settings')
django.setup()

from django.contrib.auth.models import User

User.objects.filter(username='admin').delete()
user = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
print('DONE - user id:', user.id, 'username:', user.username)