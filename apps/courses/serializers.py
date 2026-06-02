from rest_framework import serializers
from apps.accounts.models import Enrollment
from apps.courses.models import (
    Subject, Course, Module, Lesson, LessonResource, LessonProgress,
    StudentSubjectSubscription, LessonPlan
)


class SubjectSerializer(serializers.ModelSerializer):
    """Serializer for Subject model"""
    class Meta:
        model = Subject
        fields = [
            'id', 'name', 'code', 'description', 'icon', 'color',
            'is_active', 'monthly_fee', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class LessonResourceSerializer(serializers.ModelSerializer):
    """Serializer for LessonResource model"""
    file_name = serializers.SerializerMethodField()

    class Meta:
        model = LessonResource
        fields = [
            'id', 'lesson', 'title', 'file', 'file_name', 'file_type',
            'uploaded_at'
        ]
        read_only_fields = ['id', 'file_type', 'uploaded_at']

    def get_file_name(self, obj):
        return obj.file.name.split('/')[-1] if obj.file else None


class LessonProgressSerializer(serializers.ModelSerializer):
    """Serializer for LessonProgress model"""
    class Meta:
        model = LessonProgress
        fields = [
            'id', 'student', 'lesson', 'is_completed', 'completed_at',
            'watch_time_seconds'
        ]
        read_only_fields = ['id', 'student']


class LessonSerializer(serializers.ModelSerializer):
    """Serializer for Lesson model"""
    resources = LessonResourceSerializer(many=True, read_only=True)
    progress = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = [
            'id', 'module', 'title', 'lesson_type', 'status', 'description',
            'content', 'video_url', 'video_file', 'duration_minutes', 'order',
            'scheduled_at', 'meeting_link', 'is_free_preview', 'resources',
            'progress', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def get_progress(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            try:
                progress = obj.lessonprogress_set.get(student=request.user)
                return LessonProgressSerializer(progress).data
            except LessonProgress.DoesNotExist:
                return None
        return None


class ModuleSerializer(serializers.ModelSerializer):
    """Serializer for Module model"""
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta:
        model = Module
        fields = [
            'id', 'course', 'title', 'description', 'order', 'lessons',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class CourseListSerializer(serializers.ModelSerializer):
    """Serializer for Course list view"""
    teacher_name = serializers.CharField(source='teacher.get_full_name', read_only=True)
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    modules_count = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = [
            'id', 'teacher', 'teacher_name', 'subject', 'subject_name',
            'title', 'slug', 'description', 'level', 'thumbnail',
            'intro_video_url', 'is_published', 'total_lessons',
            'enrolled_count', 'modules_count', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'slug', 'total_lessons', 'enrolled_count',
            'created_at', 'updated_at'
        ]

    def get_modules_count(self, obj):
        return obj.modules.count()


class CourseDetailSerializer(CourseListSerializer):
    """Detailed serializer for Course model"""
    modules = ModuleSerializer(many=True, read_only=True)
    is_enrolled = serializers.SerializerMethodField()
    can_edit = serializers.SerializerMethodField()

    class Meta(CourseListSerializer.Meta):
        fields = CourseListSerializer.Meta.fields + ['modules', 'is_enrolled', 'can_edit']

    def get_is_enrolled(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return Enrollment.objects.filter(
                student=request.user,
                teacher=obj.teacher,
                status='approved'
            ).exists()
        return False

    def get_can_edit(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.teacher.id == request.user.id
        return False


class LessonPlanSerializer(serializers.ModelSerializer):
    """Serializer for LessonPlan model"""
    teacher_name = serializers.CharField(source='teacher.get_full_name', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)

    class Meta:
        model = LessonPlan
        fields = [
            'id', 'teacher', 'teacher_name', 'course', 'course_title',
            'title', 'objectives', 'introduction', 'main_content',
            'activities', 'assessment_plan', 'resources_needed',
            'duration_minutes', 'created_at'
        ]
        read_only_fields = ['id', 'teacher', 'created_at']


class StudentSubjectSubscriptionSerializer(serializers.ModelSerializer):
    """Serializer for StudentSubjectSubscription model"""
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    subject_code = serializers.CharField(source='subject.code', read_only=True)
    subject_monthly_fee = serializers.DecimalField(
        source='subject.monthly_fee',
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = StudentSubjectSubscription
        fields = [
            'id', 'student', 'subject', 'subject_name', 'subject_code',
            'subject_monthly_fee', 'is_active', 'subscribed_at', 'expires_at'
        ]
        read_only_fields = ['id', 'student', 'subscribed_at']
