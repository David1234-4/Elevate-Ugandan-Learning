web: gunicorn elevate.wsgi:application --bind 0.0.0.0:$PORT
worker: celery -A elevate worker --loglevel=info
beat: celery -A elevate beat --loglevel=info
