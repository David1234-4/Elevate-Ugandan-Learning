from django.urls import path
from apps.accounts.views.dashboard_views import (
    dashboard_home, admin_dashboard, admin_teachers, admin_verify_teacher,
    admin_students, admin_billing, admin_announcements, admin_contacts,
    teacher_dashboard, teacher_students, teacher_enrollment_action,
    student_dashboard, profile_view
)

app_name = 'dashboard'

urlpatterns = [
    path('', dashboard_home, name='home'),
    path('profile/', profile_view, name='profile'),

    # Admin
    path('admin/', admin_dashboard, name='admin_home'),
    path('admin/teachers/', admin_teachers, name='admin_teachers'),
    path('admin/teachers/<int:teacher_id>/action/', admin_verify_teacher, name='admin_verify_teacher'),
    path('admin/students/', admin_students, name='admin_students'),
    path('admin/billing/', admin_billing, name='admin_billing'),
    path('admin/announcements/', admin_announcements, name='admin_announcements'),
    path('admin/contacts/', admin_contacts, name='admin_contacts'),

    # Teacher
    path('teacher/', teacher_dashboard, name='teacher_home'),
    path('teacher/students/', teacher_students, name='teacher_students'),
    path('teacher/students/<int:enrollment_id>/action/', teacher_enrollment_action, name='teacher_enrollment_action'),

    # Student
    path('student/', student_dashboard, name='student_home'),
]
