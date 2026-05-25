import os

from .base import *

DEBUG = True
ALLOWED_HOSTS = ['localhost', '127.0.0.1', '0.0.0.0']

DB_HOST = os.environ.get('DB_HOST')
if DB_HOST:
	DATABASES = {
		'default': {
			'ENGINE': os.environ.get('DB_ENGINE', 'django.db.backends.postgresql'),
			'NAME': os.environ.get('DB_NAME', 'pulsenotify_db'),
			'USER': os.environ.get('DB_USER', 'pulsenotify_user'),
			'PASSWORD': os.environ.get('DB_PASSWORD', 'pulsenotify_password'),
			'HOST': DB_HOST,
			'PORT': os.environ.get('DB_PORT', '5432'),
		}
	}
else:
	DATABASES = {
		'default': {
			'ENGINE': 'django.db.backends.sqlite3',
			'NAME': BASE_DIR / 'db.sqlite3',
		}
	}
