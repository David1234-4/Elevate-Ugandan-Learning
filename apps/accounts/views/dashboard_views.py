from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from django.contrib.auth import get_user_model
from ..models import TeacherProfile, StudentProfile, Enrollment, Announcement, ContactMessage
from apps.courses.models import Course, Lesson, Subject
from apps.billing.models import Subscription, Transaction
from apps.assessments.models import Assessment, Submission
from apps.appointments.models import Appointment
from ..forms import ProfileUpdateForm

User = get_user_model()


def is_admin(user):
    return user.is_authenticated and user.is_admin


def is_teacher(user):
    return user.is_authenticated and user.is_teacher


def is_student(user):
    return user.is_authenticated and user.is_student


@login_required
def dashboard_home(request):
    user = request.user
    if user.is_admin:
        return redirect('dashboard:admin_home')
    elif user.is_teacher:
        return redirect('dashboard:teacher_home')
    else:
        return redirect('dashboard:student_home')


# ─── ADMIN DASHBOARD ─────────────────────────────────────────────────────────

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    stats = {
        'total_teachers': User.objects.filter(role='teacher').count(),
        'pending_teachers': TeacherProfile.objects.filter(status='pending').count(),
        'verified_teachers': TeacherProfile.objects.filter(status='verified').count(),
        'total_students': User.objects.filter(role='student').count(),
        'total_courses': Course.objects.filter(is_published=True).count(),
        'total_revenue': Transaction.objects.filter(status='success').aggregate(total=Sum('amount'))['total'] or 0,
        'monthly_revenue': Transaction.objects.filter(
            status='success',
            created_at__month=timezone.now().month
        ).aggregate(total=Sum('amount'))['total'] or 0,
        'active_subscriptions': Subscription.objects.filter(is_active=True).count(),
        'new_contacts': ContactMessage.objects.filter(status='new').count(),
    }
    pending_teachers = TeacherProfile.objects.filter(status='pending').select_related('user')[:5]
    recent_transactions = Transaction.objects.order_by('-created_at')[:10]
    announcements = Announcement.objects.filter(is_active=True)[:5]
    recent_students = User.objects.filter(role='student').order_by('-date_joined')[:5]

    # Monthly revenue data for chart
    from django.db.models.functions import TruncMonth
    monthly_data = Transaction.objects.filter(status='success').annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(total=Sum('amount')).order_by('month')[:6]

    context = {
        'stats': stats,
        'pending_teachers': pending_teachers,
        'recent_transactions': recent_transactions,
        'announcements': announcements,
        'recent_students': recent_students,
        'monthly_data': list(monthly_data),
        'page_title': 'Admin Dashboard',
    }
    return render(request, 'admin/dashboard.html', context)


@login_required
@user_passes_test(is_admin)
def admin_teachers(request):
    status_filter = request.GET.get('status', '')
    teachers = TeacherProfile.objects.select_related('user').all()
    if status_filter:
        teachers = teachers.filter(status=status_filter)

    context = {
        'teachers': teachers,
        'status_filter': status_filter,
        'page_title': 'Manage Teachers',
    }
    return render(request, 'admin/teachers.html', context)


@login_required
@user_passes_test(is_admin)
def admin_verify_teacher(request, teacher_id):
    profile = get_object_or_404(TeacherProfile, id=teacher_id)
    action = request.POST.get('action')

    if action == 'verify':
        profile.status = 'verified'
        profile.verified_at = timezone.now()
        profile.verified_by = request.user
        profile.save()
        profile.user.is_verified = True
        profile.user.save()
        # Send notification email
        from django.core.mail import send_mail
        from django.conf import settings
        send_mail(
            'Your Elevate Teacher Account is Verified!',
            f'Congratulations {profile.user.first_name}! Your teacher account has been verified. You can now log in and start creating courses.',
            settings.DEFAULT_FROM_EMAIL,
            [profile.user.email],
            fail_silently=True,
        )
        messages.success(request, f'{profile.user.get_full_name()} has been verified as a teacher.')

    elif action == 'reject':
        reason = request.POST.get('rejection_reason', '')
        profile.status = 'rejected'
        profile.rejection_reason = reason
        profile.save()
        from django.core.mail import send_mail
        from django.conf import settings
        send_mail(
            'Elevate Teacher Application Update',
            f'Hello {profile.user.first_name}, unfortunately your teacher application was not approved. Reason: {reason}. You may reapply after addressing these concerns.',
            settings.DEFAULT_FROM_EMAIL,
            [profile.user.email],
            fail_silently=True,
        )
        messages.warning(request, f'{profile.user.get_full_name()}\'s application has been rejected.')

    elif action == 'suspend':
        profile.status = 'suspended'
        profile.save()
        messages.warning(request, f'{profile.user.get_full_name()} has been suspended.')

    return redirect('dashboard:admin_teachers')


@login_required
@user_passes_test(is_admin)
def admin_students(request):
    students = StudentProfile.objects.select_related('user').all()
    context = {'students': students, 'page_title': 'Manage Students'}
    return render(request, 'admin/students.html', context)


@login_required
@user_passes_test(is_admin)
def admin_billing(request):
    subscriptions = Subscription.objects.select_related('user').all().order_by('-created_at')
    transactions = Transaction.objects.select_related('user').all().order_by('-created_at')[:50]
    stats = {
        'total_revenue': Transaction.objects.filter(status='success').aggregate(total=Sum('amount'))['total'] or 0,
        'active_subs': Subscription.objects.filter(is_active=True).count(),
    }
    context = {
        'subscriptions': subscriptions, 'transactions': transactions,
        'stats': stats, 'page_title': 'Billing & Revenue',
    }
    return render(request, 'admin/billing.html', context)


@login_required
@user_passes_test(is_admin)
def admin_announcements(request):
    from ..models import Announcement
    announcements = Announcement.objects.select_related('created_by').all()
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        target = request.POST.get('target', 'all')
        priority = request.POST.get('priority', 0)
        Announcement.objects.create(
            title=title, content=content, target=target,
            priority=priority, created_by=request.user
        )
        messages.success(request, 'Announcement published!')
        return redirect('dashboard:admin_announcements')
    return render(request, 'admin/announcements.html', {'announcements': announcements, 'page_title': 'Announcements'})


@login_required
@user_passes_test(is_admin)
def admin_contacts(request):
    contacts = ContactMessage.objects.all()
    return render(request, 'admin/contacts.html', {'contacts': contacts, 'page_title': 'Contact Messages'})


# ─── TEACHER DASHBOARD ───────────────────────────────────────────────────────

@login_required
@user_passes_test(is_teacher)
def teacher_dashboard(request):
    teacher = request.user
    try:
        profile = teacher.teacher_profile
    except TeacherProfile.DoesNotExist:
        messages.error(request, 'Teacher profile not found.')
        return redirect('landing:home')

    my_students = Enrollment.objects.filter(teacher=teacher, status='approved').count()
    my_courses = Course.objects.filter(teacher=teacher).count()
    upcoming_appointments = Appointment.objects.filter(
        teacher=teacher, status='approved',
        scheduled_at__gte=timezone.now()
    ).order_by('scheduled_at')[:5]
    pending_submissions = Submission.objects.filter(
        assessment__course__teacher=teacher, is_graded=False
    ).count()
    recent_enrollments = Enrollment.objects.filter(
        teacher=teacher
    ).select_related('student').order_by('-enrolled_at')[:5]
    active_subscription = Subscription.objects.filter(user=teacher, is_active=True).first()

    context = {
        'profile': profile,
        'my_students': my_students,
        'my_courses': my_courses,
        'upcoming_appointments': upcoming_appointments,
        'pending_submissions': pending_submissions,
        'recent_enrollments': recent_enrollments,
        'active_subscription': active_subscription,
        'subscription_active': profile.subscription_active,
        'page_title': 'Teacher Dashboard',
    }
    return render(request, 'teacher/dashboard.html', context)


@login_required
@user_passes_test(is_teacher)
def teacher_students(request):
    enrollments = Enrollment.objects.filter(
        teacher=request.user
    ).select_related('student', 'student__student_profile').order_by('-enrolled_at')
    context = {'enrollments': enrollments, 'page_title': 'My Students'}
    return render(request, 'teacher/students.html', context)


@login_required
@user_passes_test(is_teacher)
def teacher_enrollment_action(request, enrollment_id):
    enrollment = get_object_or_404(Enrollment, id=enrollment_id, teacher=request.user)
    action = request.POST.get('action')
    if action == 'approve':
        enrollment.status = 'approved'
        enrollment.approved_at = timezone.now()
        enrollment.save()
        messages.success(request, f'{enrollment.student.get_full_name()} has been enrolled.')
    elif action == 'reject':
        enrollment.status = 'rejected'
        enrollment.rejection_reason = request.POST.get('reason', '')
        enrollment.save()
        messages.warning(request, f'Enrollment for {enrollment.student.get_full_name()} rejected.')
    return redirect('dashboard:teacher_students')


# ─── STUDENT DASHBOARD ───────────────────────────────────────────────────────

@login_required
@user_passes_test(is_student)
def student_dashboard(request):
    student = request.user
    try:
        profile = student.student_profile
    except StudentProfile.DoesNotExist:
        messages.error(request, 'Student profile not found.')
        return redirect('landing:home')

    my_enrollments = Enrollment.objects.filter(
        student=student, status='approved'
    ).select_related('teacher', 'teacher__teacher_profile')

    subscribed_subjects = Subject.objects.filter(
        studentsubjectsubscription__student=student,
        studentsubjectsubscription__is_active=True
    )

    upcoming_lessons = Lesson.objects.filter(
        module__course__teacher__teacher_enrollments__student=student,
        module__course__teacher__teacher_enrollments__status='approved',
        scheduled_at__gte=timezone.now(),
        lesson_type='video_live',
    ).order_by('scheduled_at')[:5]

    pending_assignments = Submission.objects.filter(
        student=student, is_graded=False
    ).count()

    upcoming_appointments = Appointment.objects.filter(
        student=student, status='approved',
        scheduled_at__gte=timezone.now()
    ).order_by('scheduled_at')[:3]

    context = {
        'profile': profile,
        'my_enrollments': my_enrollments,
        'subscribed_subjects': subscribed_subjects,
        'upcoming_lessons': upcoming_lessons,
        'pending_assignments': pending_assignments,
        'upcoming_appointments': upcoming_appointments,
        'page_title': 'Student Dashboard',
    }
    return render(request, 'student/dashboard.html', context)


# ─── SHARED PROFILE VIEWS ────────────────────────────────────────────────────

@login_required
def profile_view(request):
    form = ProfileUpdateForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('dashboard:profile')
    return render(request, 'accounts/profile.html', {'form': form, 'page_title': 'My Profile'})
