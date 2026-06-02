from __future__ import absolute_import
import os
from celery import Celery

# Use DJANGO_SETTINGS_MODULE if provided, otherwise fall back to base settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', os.getenv('DJANGO_SETTINGS_MODULE', 'elevate.settings.base'))

app = Celery('elevate')

# Read configuration from Django settings with `CELERY_` namespace
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks from installed apps (expects tasks.py in apps)
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
