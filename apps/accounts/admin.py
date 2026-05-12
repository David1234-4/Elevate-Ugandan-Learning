from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, TeacherProfile, StudentProfile, Enrollment, Announcement, ContactMessage, PasswordResetToken


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'get_full_name', 'role', 'is_verified', 'email_verified', 'date_joined']
    list_filter = ['role', 'is_verified', 'email_verified', 'is_active']
    search_fields = ['email', 'first_name', 'last_name']
    ordering = ['-date_joined']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Elevate Info', {'fields': ('role', 'phone', 'avatar', 'bio', 'is_verified', 'email_verified', 'district', 'date_of_birth')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Elevate Info', {'fields': ('email', 'role', 'first_name', 'last_name', 'phone')}),
    )


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'specialization', 'status', 'qualification', 'subscription_active', 'created_at']
    list_filter = ['status', 'qualification', 'subscription_active']
    search_fields = ['user__email', 'user__first_name', 'specialization']
    raw_id_fields = ['user', 'verified_by']
    actions = ['verify_teachers', 'suspend_teachers']

    def verify_teachers(self, request, queryset):
        from django.utils import timezone
        queryset.update(status='verified', verified_at=timezone.now(), verified_by=request.user)
        User.objects.filter(teacher_profile__in=queryset).update(is_verified=True)
        self.message_user(request, f"{queryset.count()} teachers verified.")
    verify_teachers.short_description = "Verify selected teachers"

    def suspend_teachers(self, request, queryset):
        queryset.update(status='suspended')
        self.message_user(request, f"{queryset.count()} teachers suspended.")
    suspend_teachers.short_description = "Suspend selected teachers"


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'student_id', 'level', 'school', 'enrollment_date']
    list_filter = ['level', 'is_active']
    search_fields = ['user__email', 'user__first_name', 'student_id']


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'teacher', 'status', 'enrolled_at']
    list_filter = ['status']
    search_fields = ['student__email', 'teacher__email']


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ['title', 'target', 'created_by', 'is_active', 'created_at']
    list_filter = ['target', 'is_active']


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['name', 'email', 'subject']
