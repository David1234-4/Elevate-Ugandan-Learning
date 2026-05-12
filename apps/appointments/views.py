from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Appointment, TeacherAvailability
from django.contrib.auth import get_user_model

User = get_user_model()


@login_required
def appointment_list(request):
    user = request.user
    if user.is_teacher:
        appointments = Appointment.objects.filter(teacher=user).select_related('student').order_by('-created_at')
    else:
        appointments = Appointment.objects.filter(student=user).select_related('teacher').order_by('-created_at')
    return render(request, 'appointments/list.html', {'appointments': appointments, 'page_title': 'Appointments'})


@login_required
def appointment_request(request, teacher_id):
    if not request.user.is_student:
        messages.error(request, 'Only students can request appointments.')
        return redirect('appointments:list')
    teacher = get_object_or_404(User, id=teacher_id, role='teacher')
    availability = TeacherAvailability.objects.filter(teacher=teacher, is_active=True)

    if request.method == 'POST':
        Appointment.objects.create(
            student=request.user,
            teacher=teacher,
            subject=request.POST.get('subject', ''),
            description=request.POST.get('description', ''),
            appointment_type=request.POST.get('appointment_type', 'video_call'),
            scheduled_at=request.POST.get('preferred_time') or None,
        )
        messages.success(request, f'Appointment request sent to {teacher.get_full_name()}!')
        return redirect('appointments:list')

    return render(request, 'appointments/request.html', {
        'teacher': teacher, 'availability': availability, 'page_title': 'Request Appointment'
    })


@login_required
def appointment_detail(request, appointment_id):
    apt = get_object_or_404(Appointment, id=appointment_id)
    if apt.student != request.user and apt.teacher != request.user:
        messages.error(request, 'Access denied.')
        return redirect('appointments:list')

    if request.method == 'POST' and apt.teacher == request.user:
        action = request.POST.get('action')
        if action == 'approve':
            apt.status = 'approved'
            apt.scheduled_at = request.POST.get('scheduled_at') or apt.scheduled_at
            apt.meeting_link = request.POST.get('meeting_link', '')
            apt.save()
            messages.success(request, 'Appointment approved!')
        elif action == 'reject':
            apt.status = 'rejected'
            apt.rejection_reason = request.POST.get('rejection_reason', '')
            apt.save()
            messages.warning(request, 'Appointment rejected.')
        elif action == 'complete':
            apt.status = 'completed'
            apt.teacher_notes = request.POST.get('teacher_notes', '')
            apt.save()
        return redirect('appointments:detail', appointment_id=appointment_id)

    return render(request, 'appointments/detail.html', {'apt': apt, 'page_title': 'Appointment Details'})


@login_required
def manage_availability(request):
    if not request.user.is_teacher:
        return redirect('appointments:list')
    availability = TeacherAvailability.objects.filter(teacher=request.user)

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add':
            TeacherAvailability.objects.get_or_create(
                teacher=request.user,
                day_of_week=request.POST.get('day_of_week'),
                start_time=request.POST.get('start_time'),
                defaults={'end_time': request.POST.get('end_time', '17:00')}
            )
            messages.success(request, 'Availability slot added!')
        elif action == 'delete':
            slot_id = request.POST.get('slot_id')
            TeacherAvailability.objects.filter(id=slot_id, teacher=request.user).delete()
            messages.success(request, 'Slot removed.')
        return redirect('appointments:availability')

    return render(request, 'appointments/availability.html', {
        'availability': availability,
        'days': TeacherAvailability.DAY_CHOICES,
        'page_title': 'Manage Availability',
    })
