from django.utils import timezone

from .models import StudentProfile


def create_user_profile(backend, user, response, *args, **kwargs):
    """Create or update a user profile after social auth login.

    This pipeline runs after the user record is created by social-auth.
    It marks the account as verified and creates a default student profile
    so Google sign-in users can access the platform immediately.
    """
    if backend.name != 'google-oauth2':
        return

    user.email_verified = True
    user.is_verified = True
    if not user.username:
        user.username = user.email.split('@')[0]
    if not user.role:
        user.role = 'student'

    user.save(update_fields=['email_verified', 'is_verified', 'username', 'role'])

    if not hasattr(user, 'student_profile'):
        StudentProfile.objects.create(user=user)
