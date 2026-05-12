import secrets
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from axes.decorators import axes_dispatch
from ..forms import (
    LoginForm, StudentRegistrationForm, TeacherRegistrationForm,
    PasswordResetRequestForm, PasswordResetConfirmForm, ProfileUpdateForm
)
from ..models import PasswordResetToken, User

User = get_user_model()


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')

    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.get_user()
            if not form.cleaned_data.get('remember_me'):
                request.session.set_expiry(0)
            login(request, user)
            user.update_last_seen()
            messages.success(request, f'Welcome back, {user.first_name}!')
            next_url = request.GET.get('next', 'dashboard:home')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid email or password. Please try again.')

    return render(request, 'auth/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('landing:home')


def register_student(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')

    form = StudentRegistrationForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.save()
            send_verification_email(request, user)
            messages.success(request, 'Account created! Please check your email to verify your account.')
            return redirect('auth:login')
        else:
            messages.error(request, 'Please correct the errors below.')

    return render(request, 'auth/register_student.html', {'form': form})


def register_teacher(request):
    if request.user.is_authenticated:
        return redirect('dashboard:home')

    form = TeacherRegistrationForm(request.POST or None, request.FILES or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.save()
            send_verification_email(request, user)
            messages.success(request, 'Application submitted! Our team will review and verify your account within 24-48 hours.')
            return redirect('auth:login')
        else:
            messages.error(request, 'Please correct the errors below.')

    return render(request, 'auth/register_teacher.html', {'form': form})


def send_verification_email(request, user):
    token = secrets.token_urlsafe(32)
    user.email_verification_token = token
    user.save(update_fields=['email_verification_token'])
    verify_url = request.build_absolute_uri(
        reverse('auth:verify_email', kwargs={'token': token})
    )
    try:
        send_mail(
            subject='Verify Your Elevate Account',
            message=f"""
Hello {user.first_name},

Welcome to Elevate — Uganda's premier learning platform!

Please verify your email address by clicking the link below:
{verify_url}

This link expires in 24 hours.

If you did not create an account, please ignore this email.

Best regards,
The Elevate Team
            """,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=True,
        )
    except Exception:
        pass


def verify_email(request, token):
    user = get_object_or_404(User, email_verification_token=token)
    if not user.email_verified:
        user.email_verified = True
        user.email_verification_token = ''
        user.save(update_fields=['email_verified', 'email_verification_token'])
        messages.success(request, 'Email verified successfully! You can now log in.')
    else:
        messages.info(request, 'Your email is already verified.')
    return redirect('auth:login')


def password_reset_request(request):
    form = PasswordResetRequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email']
        try:
            user = User.objects.get(email=email)
            token = secrets.token_urlsafe(32)
            PasswordResetToken.objects.create(user=user, token=token)
            reset_url = request.build_absolute_uri(
                reverse('auth:password_reset_confirm', kwargs={'token': token})
            )
            send_mail(
                subject='Reset Your Elevate Password',
                message=f"""
Hello {user.first_name},

We received a request to reset your Elevate account password.

Click the link below to reset your password:
{reset_url}

This link expires in 1 hour. If you didn't request this, please ignore this email.

Best regards,
The Elevate Team
                """,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=True,
            )
        except User.DoesNotExist:
            pass  # Don't reveal if email exists
        messages.success(request, 'If an account exists with this email, you will receive reset instructions shortly.')
        return redirect('auth:login')

    return render(request, 'auth/password_reset_request.html', {'form': form})


def password_reset_confirm(request, token):
    reset_token = get_object_or_404(PasswordResetToken, token=token)
    if not reset_token.is_valid():
        messages.error(request, 'This reset link has expired or already been used. Please request a new one.')
        return redirect('auth:password_reset_request')

    form = PasswordResetConfirmForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = reset_token.user
        user.set_password(form.cleaned_data['password1'])
        user.save()
        reset_token.is_used = True
        reset_token.save()
        messages.success(request, 'Password reset successful! You can now log in with your new password.')
        return redirect('auth:login')

    return render(request, 'auth/password_reset_confirm.html', {'form': form, 'token': token})


def lockout_view(request, credentials, *args, **kwargs):
    return render(request, 'auth/lockout.html', status=403)


def error_403(request, exception=None):
    return render(request, 'errors/403.html', status=403)


def error_404(request, exception=None):
    return render(request, 'errors/404.html', status=404)


def error_500(request):
    return render(request, 'errors/500.html', status=500)
