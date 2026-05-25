import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pulse_notify.settings.local')

app = Celery('pulse_notify')
# Read broker/backend from env or fall back to local Redis.
app.conf.broker_url = os.environ.get('CELERY_BROKER_URL', 'redis://localhost:6379/0')
app.conf.result_backend = os.environ.get('CELERY_RESULT_BACKEND', app.conf.broker_url)

# Optional: keep celery config in Django settings namespace
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks from installed apps
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
