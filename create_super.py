import os
import django
import dj_database_url

# Make sure DATABASE_URL is loaded
database_url = os.environ.get('DATABASE_URL')
if database_url:
    os.environ['DATABASE_URL'] = database_url

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bizbill.settings')
django.setup()

from django.contrib.auth.models import User

print('Database:', os.environ.get('DATABASE_URL', 'NOT SET')[:50])
print('Total users before:', User.objects.count())

User.objects.all().delete()
user = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
print('Created:', user.username, user.id)
print('Total users after:', User.objects.count())