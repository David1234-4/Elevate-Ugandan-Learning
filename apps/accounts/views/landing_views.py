from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Q
from ..models import TeacherProfile, Enrollment, Announcement
from ..forms import ContactForm
from apps.courses.models import Subject

User = get_user_model()


def landing_home(request):
    featured_teachers = User.objects.filter(
        role='teacher',
        teacher_profile__status='verified'
    ).select_related('teacher_profile').order_by('-teacher_profile__rating')[:6]

    subjects = Subject.objects.filter(is_active=True)[:8]
    announcements = Announcement.objects.filter(is_active=True, target__in=['all', 'students'])[:3]

    context = {
        'featured_teachers': featured_teachers,
        'subjects': subjects,
        'announcements': announcements,
        'total_teachers': User.objects.filter(role='teacher', teacher_profile__status='verified').count(),
        'total_students': User.objects.filter(role='student').count(),
        'total_subjects': Subject.objects.filter(is_active=True).count(),
    }
    return render(request, 'landing/home.html', context)


def teachers_list(request):
    query = request.GET.get('q', '')
    subject_filter = request.GET.get('subject', '')

    teachers = User.objects.filter(
        role='teacher', teacher_profile__status='verified'
    ).select_related('teacher_profile')

    if query:
        teachers = teachers.filter(
            Q(first_name__icontains=query) | Q(last_name__icontains=query) |
            Q(teacher_profile__specialization__icontains=query)
        )
    if subject_filter:
        teachers = teachers.filter(
            courses__subject__id=subject_filter
        ).distinct()

    subjects = Subject.objects.filter(is_active=True)
    context = {
        'teachers': teachers,
        'subjects': subjects,
        'query': query,
        'subject_filter': subject_filter,
        'page_title': 'Browse Teachers',
    }
    return render(request, 'landing/teachers.html', context)


def teacher_public_profile(request, teacher_id):
    teacher = get_object_or_404(
        User, id=teacher_id, role='teacher', teacher_profile__status='verified'
    )
    courses = teacher.courses.filter(is_published=True)
    already_enrolled = False
    pending = False

    if request.user.is_authenticated and request.user.is_student:
        enrollment = Enrollment.objects.filter(student=request.user, teacher=teacher).first()
        if enrollment:
            already_enrolled = enrollment.status == 'approved'
            pending = enrollment.status == 'pending'

    context = {
        'teacher': teacher,
        'courses': courses,
        'already_enrolled': already_enrolled,
        'pending': pending,
        'page_title': f'{teacher.get_full_name()} - Teacher Profile',
    }
    return render(request, 'landing/teacher_profile.html', context)


def apply_enrollment(request, teacher_id):
    if not request.user.is_authenticated:
        messages.info(request, 'Please log in to apply for a program.')
        return redirect('auth:login')
    if not request.user.is_student:
        messages.error(request, 'Only students can apply for programs.')
        return redirect('landing:teacher_profile', teacher_id=teacher_id)

    teacher = get_object_or_404(User, id=teacher_id, role='teacher')
    if Enrollment.objects.filter(student=request.user, teacher=teacher).exists():
        messages.info(request, 'You have already applied or are enrolled with this teacher.')
        return redirect('landing:teacher_profile', teacher_id=teacher_id)

    if request.method == 'POST':
        message = request.POST.get('message', '')
        Enrollment.objects.create(
            student=request.user,
            teacher=teacher,
            application_message=message,
            status='pending'
        )
        messages.success(request, f'Application sent to {teacher.get_full_name()}! You will be notified once reviewed.')
        return redirect('landing:teacher_profile', teacher_id=teacher_id)

    return render(request, 'landing/apply.html', {'teacher': teacher})


def contact_view(request):
    form = ContactForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        from ..models import ContactMessage
        ContactMessage.objects.create(
            name=form.cleaned_data['name'],
            email=form.cleaned_data['email'],
            subject=form.cleaned_data['subject'],
            message=form.cleaned_data['message'],
        )
        messages.success(request, 'Message sent! We will get back to you within 24 hours.')
        return redirect('landing:contact')
    return render(request, 'landing/contact.html', {'form': form, 'page_title': 'Contact Us'})


def about_view(request):
    return render(request, 'landing/about.html', {'page_title': 'About Elevate'})
