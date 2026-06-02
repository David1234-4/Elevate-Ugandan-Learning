from django.db.models import Q
from rest_framework import viewsets, permissions
from rest_framework.exceptions import PermissionDenied

from apps.accounts.models import Enrollment
from apps.courses.models import (
    Subject, Course, Module, Lesson, LessonResource,
    LessonProgress, StudentSubjectSubscription, LessonPlan
)
from apps.courses.serializers import (
    SubjectSerializer, CourseListSerializer, CourseDetailSerializer,
    ModuleSerializer, LessonSerializer, LessonResourceSerializer,
    LessonProgressSerializer, StudentSubjectSubscriptionSerializer,
    LessonPlanSerializer
)


class SubjectViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Subject.objects.filter(is_active=True)
    serializer_class = SubjectSerializer
    permission_classes = [permissions.AllowAny]


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.select_related('teacher', 'subject').all()
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Course.objects.filter(is_published=True)
        if user.role == 'admin':
            return Course.objects.all()
        if user.role == 'teacher':
            return Course.objects.filter(teacher=user)
        if user.role == 'student':
            teacher_ids = Enrollment.objects.filter(
                student=user,
                status='approved'
            ).values_list('teacher', flat=True)
            return Course.objects.filter(
                teacher__in=teacher_ids,
                is_published=True
            )
        return Course.objects.filter(is_published=True)

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return CourseDetailSerializer
        return CourseListSerializer

    def perform_create(self, serializer):
        if not self.request.user.is_authenticated or self.request.user.role not in ['teacher', 'admin']:
            raise PermissionDenied('Only teachers or administrators can create courses.')
        serializer.save(teacher=self.request.user)

    def perform_update(self, serializer):
        course = self.get_object()
        if self.request.user != course.teacher and self.request.user.role != 'admin':
            raise PermissionDenied('Only the course owner or admin can update this course.')
        serializer.save()

    def perform_destroy(self, instance):
        if self.request.user != instance.teacher and self.request.user.role != 'admin':
            raise PermissionDenied('Only the course owner or admin can delete this course.')
        instance.delete()


class ModuleViewSet(viewsets.ModelViewSet):
    queryset = Module.objects.select_related('course').all()
    serializer_class = ModuleSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        if not self.request.user.is_authenticated or self.request.user.role not in ['teacher', 'admin']:
            raise PermissionDenied('Only teachers or administrators can create modules.')
        serializer.save()

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.role == 'teacher':
            return Module.objects.filter(course__teacher=user)
        return Module.objects.all()


class LessonViewSet(viewsets.ModelViewSet):
    serializer_class = LessonSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        base = Lesson.objects.select_related('module__course')
        if not user.is_authenticated:
            return base.filter(is_free_preview=True)
        if user.role == 'admin':
            return base.all()
        if user.role == 'teacher':
            return base.filter(module__course__teacher=user)
        if user.role == 'student':
            teacher_ids = Enrollment.objects.filter(
                student=user,
                status='approved'
            ).values_list('teacher', flat=True)
            return base.filter(
                Q(module__course__teacher__in=teacher_ids, module__course__is_published=True) |
                Q(is_free_preview=True)
            )
        return base.filter(is_free_preview=True)

    def perform_create(self, serializer):
        if not self.request.user.is_authenticated or self.request.user.role not in ['teacher', 'admin']:
            raise PermissionDenied('Only teachers or administrators can create lessons.')
        serializer.save()

    def perform_update(self, serializer):
        lesson = self.get_object()
        if self.request.user != lesson.module.course.teacher and self.request.user.role != 'admin':
            raise PermissionDenied('Only the lesson owner or admin can update this lesson.')
        serializer.save()

    def perform_destroy(self, instance):
        if self.request.user != instance.module.course.teacher and self.request.user.role != 'admin':
            raise PermissionDenied('Only the lesson owner or admin can delete this lesson.')
        instance.delete()


class LessonResourceViewSet(viewsets.ModelViewSet):
    queryset = LessonResource.objects.select_related('lesson').all()
    serializer_class = LessonResourceSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        if not self.request.user.is_authenticated or self.request.user.role not in ['teacher', 'admin']:
            raise PermissionDenied('Only teachers or administrators can add lesson resources.')
        serializer.save()


class LessonProgressViewSet(viewsets.ModelViewSet):
    serializer_class = LessonProgressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return LessonProgress.objects.all()
        return LessonProgress.objects.filter(student=user)

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


class StudentSubjectSubscriptionViewSet(viewsets.ModelViewSet):
    serializer_class = StudentSubjectSubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return StudentSubjectSubscription.objects.all()
        return StudentSubjectSubscription.objects.filter(student=user)

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


class LessonPlanViewSet(viewsets.ModelViewSet):
    serializer_class = LessonPlanSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return LessonPlan.objects.all()
        return LessonPlan.objects.filter(teacher=user)

    def perform_create(self, serializer):
        if not self.request.user.role in ['teacher', 'admin']:
            raise PermissionDenied('Only teachers or administrators can create lesson plans.')
        serializer.save(teacher=self.request.user)

    def perform_update(self, serializer):
        lesson_plan = self.get_object()
        if self.request.user != lesson_plan.teacher and self.request.user.role != 'admin':
            raise PermissionDenied('Only the owner or admin can update this lesson plan.')
        serializer.save()
