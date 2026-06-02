from rest_framework import serializers
from apps.appointments.models import Appointment, TeacherAvailability


class TeacherAvailabilitySerializer(serializers.ModelSerializer):
    """Serializer for TeacherAvailability model"""
    teacher_name = serializers.CharField(source='teacher.get_full_name', read_only=True)
    day_name = serializers.SerializerMethodField()

    class Meta:
        model = TeacherAvailability
        fields = [
            'id', 'teacher', 'teacher_name', 'day_of_week', 'day_name',
            'start_time', 'end_time', 'is_active'
        ]
        read_only_fields = ['id', 'teacher']

    def get_day_name(self, obj):
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        return days[obj.day_of_week]


class AppointmentListSerializer(serializers.ModelSerializer):
    """Serializer for Appointment list view"""
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    teacher_name = serializers.CharField(source='teacher.get_full_name', read_only=True)
    teacher_email = serializers.EmailField(source='teacher.email', read_only=True)

    class Meta:
        model = Appointment
        fields = [
            'id', 'student', 'student_name', 'teacher', 'teacher_name',
            'teacher_email', 'subject', 'appointment_type', 'status',
            'scheduled_at', 'duration_minutes', 'created_at'
        ]
        read_only_fields = [
            'id', 'student', 'created_at'
        ]


class AppointmentDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for Appointment model"""
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    student_email = serializers.EmailField(source='student.email', read_only=True)
    student_phone = serializers.CharField(source='student.phone', read_only=True)
    teacher_name = serializers.CharField(source='teacher.get_full_name', read_only=True)
    teacher_email = serializers.EmailField(source='teacher.email', read_only=True)
    teacher_phone = serializers.CharField(source='teacher.phone', read_only=True)

    class Meta:
        model = Appointment
        fields = [
            'id', 'student', 'student_name', 'student_email', 'student_phone',
            'teacher', 'teacher_name', 'teacher_email', 'teacher_phone',
            'subject', 'description', 'appointment_type', 'status',
            'scheduled_at', 'duration_minutes', 'meeting_link',
            'rejection_reason', 'teacher_notes', 'created_at'
        ]
        read_only_fields = [
            'id', 'student', 'meeting_link', 'created_at'
        ]


class AppointmentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Appointment"""
    class Meta:
        model = Appointment
        fields = [
            'teacher', 'subject', 'description', 'appointment_type',
            'scheduled_at', 'duration_minutes'
        ]

    def create(self, validated_data):
        return Appointment.objects.create(
            student=self.context['request'].user,
            **validated_data
        )


class AppointmentApproveSerializer(serializers.Serializer):
    """Serializer for approving Appointment"""
    meeting_link = serializers.URLField(required=False, allow_blank=True)
    teacher_notes = serializers.CharField(required=False, allow_blank=True)

    def update(self, instance, validated_data):
        instance.status = 'approved'
        if 'meeting_link' in validated_data:
            instance.meeting_link = validated_data['meeting_link']
        if 'teacher_notes' in validated_data:
            instance.teacher_notes = validated_data['teacher_notes']
        instance.save()
        return instance


class AppointmentRejectSerializer(serializers.Serializer):
    """Serializer for rejecting Appointment"""
    rejection_reason = serializers.CharField()

    def update(self, instance, validated_data):
        instance.status = 'rejected'
        instance.rejection_reason = validated_data['rejection_reason']
        instance.save()
        return instance


class AppointmentCancelSerializer(serializers.Serializer):
    """Serializer for cancelling Appointment"""
    reason = serializers.CharField(required=False, allow_blank=True)

    def update(self, instance, validated_data):
        instance.status = 'cancelled'
        instance.save()
        return instance
