from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings


@shared_task
def send_welcome_email(to_email: str):
    subject = f"Welcome to {getattr(settings, 'PLATFORM_NAME', 'Elevate')}"
    message = "Welcome to the platform — we're glad to have you!"
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@elevate.co.ug')
    try:
        send_mail(subject, message, from_email, [to_email])
    except Exception:
        # In development you may not have email configured; swallow errors
        print(f"Failed to send welcome email to {to_email}")
