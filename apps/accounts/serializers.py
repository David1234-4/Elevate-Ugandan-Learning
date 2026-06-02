from rest_framework import serializers
from django.contrib.auth import authenticate
from django.utils.translation import gettext_lazy as _
from .models import (
    User, TeacherProfile, StudentProfile, Enrollment,
    Announcement, ContactMessage, PasswordResetToken
)
from apps.courses.models import StudentSubjectSubscription


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'phone',
            'avatar', 'bio', 'role', 'is_verified', 'email_verified',
            'date_of_birth', 'district', 'last_seen', 'created_at',
            'is_active'
        ]
        read_only_fields = ['id', 'created_at', 'last_seen', 'email_verified']


class UserDetailSerializer(UserSerializer):
    """Detailed serializer for User model with related data"""
    teacher_profile = serializers.SerializerMethodField()
    student_profile = serializers.SerializerMethodField()

    class Meta(UserSerializer.Meta):
        fields = UserSerializer.Meta.fields + ['teacher_profile', 'student_profile']

    def get_teacher_profile(self, obj):
        if hasattr(obj, 'teacher_profile'):
            return TeacherProfileSerializer(obj.teacher_profile).data
        return None

    def get_student_profile(self, obj):
        if hasattr(obj, 'student_profile'):
            return StudentProfileSerializer(obj.student_profile).data
        return None


class TeacherProfileSerializer(serializers.ModelSerializer):
    """Serializer for TeacherProfile model"""
    user = UserSerializer(read_only=True)

    class Meta:
        model = TeacherProfile
        fields = [
            'id', 'user', 'status', 'qualification', 'specialization',
            'institution', 'years_experience', 'national_id',
            'national_id_document', 'certificate_document', 'rating',
            'total_students', 'total_courses', 'verified_by', 'verified_at',
            'rejection_reason', 'subscription_active', 'created_at'
        ]
        read_only_fields = [
            'id', 'user', 'rating', 'total_students', 'total_courses',
            'verified_by', 'verified_at', 'created_at'
        ]


class StudentProfileSerializer(serializers.ModelSerializer):
    """Serializer for StudentProfile model"""
    user = UserSerializer(read_only=True)

    class Meta:
        model = StudentProfile
        fields = [
            'id', 'user', 'level', 'school', 'parent_name', 'parent_phone',
            'parent_email', 'student_id', 'enrollment_date', 'is_active'
        ]
        read_only_fields = ['id', 'user', 'student_id', 'enrollment_date']


class EnrollmentSerializer(serializers.ModelSerializer):
    """Serializer for Enrollment model"""
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    teacher_name = serializers.CharField(source='teacher.get_full_name', read_only=True)
    teacher_email = serializers.EmailField(source='teacher.email', read_only=True)

    class Meta:
        model = Enrollment
        fields = [
            'id', 'student', 'student_name', 'teacher', 'teacher_name',
            'teacher_email', 'status', 'application_message', 'rejection_reason',
            'enrolled_at', 'approved_at', 'created_at'
        ]
        read_only_fields = ['id', 'enrolled_at', 'approved_at', 'created_at']


class AnnouncementSerializer(serializers.ModelSerializer):
    """Serializer for Announcement model"""
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)

    class Meta:
        model = Announcement
        fields = [
            'id', 'title', 'content', 'target', 'created_by', 'created_by_name',
            'is_active', 'priority', 'created_at'
        ]
        read_only_fields = ['id', 'created_by', 'created_at']


class ContactMessageSerializer(serializers.ModelSerializer):
    """Serializer for ContactMessage model"""
    class Meta:
        model = ContactMessage
        fields = [
            'id', 'name', 'email', 'subject', 'message', 'status',
            'admin_reply', 'created_at', 'replied_at'
        ]
        read_only_fields = ['id', 'status', 'admin_reply', 'created_at', 'replied_at']


class AuthTokenSerializer(serializers.Serializer):
    """Serializer for token authentication"""
    email = serializers.EmailField()
    password = serializers.CharField(
        style={'input_type': 'password'},
        trim_whitespace=False
    )
    token = serializers.CharField(
        label=_("Token"),
        read_only=True
    )

    def validate(self, attrs):
        email = attrs.get('email')
        password = attrs.get('password')

        if email and password:
            user = authenticate(
                request=self.context.get('request'),
                username=email,
                password=password
            )
            if not user:
                msg = _('Unable to log in with provided credentials.')
                raise serializers.ValidationError(msg, code='authorization')
        else:
            msg = _('Must include "email" and "password".')
            raise serializers.ValidationError(msg, code='required')

        attrs['user'] = user
        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for changing password"""
    old_password = serializers.CharField(style={'input_type': 'password'})
    new_password = serializers.CharField(style={'input_type': 'password'})

    def validate_new_password(self, value):
        if len(value) < 8:
            raise serializers.ValidationError(
                _("Password must be at least 8 characters long.")
            )
        return value

    def validate(self, attrs):
        user = self.context['request'].user
        if not user.check_password(attrs['old_password']):
            raise serializers.ValidationError(
                {'old_password': _("Old password is incorrect.")}
            )
        return attrs


class PasswordResetRequestSerializer(serializers.Serializer):
    """Serializer for password reset request"""
    email = serializers.EmailField()

    def validate_email(self, value):
        try:
            User.objects.get(email=value)
        except User.DoesNotExist:
            raise serializers.ValidationError(
                _("No user found with this email address.")
            )
        return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Serializer for password reset confirmation"""
    token = serializers.CharField()
    new_password = serializers.CharField(style={'input_type': 'password'})

    def validate_new_password(self, value):
        if len(value) < 8:
            raise serializers.ValidationError(
                _("Password must be at least 8 characters long.")
            )
        return value

    def validate_token(self, value):
        try:
            PasswordResetToken.objects.get(token=value, is_used=False)
        except PasswordResetToken.DoesNotExist:
            raise serializers.ValidationError(
                _("Invalid or expired password reset token.")
            )
        return value


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'},
        min_length=8
    )
    password_confirm = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'}
    )
    role = serializers.ChoiceField(choices=['student', 'teacher'])

    class Meta:
        model = User
        fields = [
            'email', 'first_name', 'last_name', 'phone', 'date_of_birth',
            'district', 'password', 'password_confirm', 'role'
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError(
                {'password': _("Passwords do not match.")}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        role = validated_data.pop('role', 'student')

        user = User.objects.create_user(
            role=role,
            **validated_data
        )
        user.set_password(password)
        user.save()

        # Create profile based on role
        if role == 'teacher':
            TeacherProfile.objects.create(user=user)
        elif role == 'student':
            StudentProfile.objects.create(user=user)

        return user
