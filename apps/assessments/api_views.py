from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied

from apps.assessments.models import Assessment, Question, Choice, Submission, QuizAnswer
from apps.assessments.serializers import (
    AssessmentListSerializer, AssessmentDetailSerializer,
    QuestionSerializer, ChoiceSerializer, SubmissionListSerializer,
    SubmissionDetailSerializer, SubmissionCreateSerializer,
    SubmissionGradeSerializer, QuizAnswerSerializer
)
from apps.accounts.models import Enrollment


class AssessmentViewSet(viewsets.ModelViewSet):
    queryset = Assessment.objects.select_related('course').all()
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Assessment.objects.filter(is_published=True)
        if user.role == 'admin':
            return Assessment.objects.all()
        if user.role == 'teacher':
            return Assessment.objects.filter(course__teacher=user)
        if user.role == 'student':
            teacher_ids = Enrollment.objects.filter(
                student=user,
                status='approved'
            ).values_list('teacher', flat=True)
            return Assessment.objects.filter(course__teacher__in=teacher_ids, is_published=True)
        return Assessment.objects.filter(is_published=True)

    def get_serializer_class(self):
        if self.action in ['retrieve']:
            return AssessmentDetailSerializer
        return AssessmentListSerializer

    def perform_create(self, serializer):
        if not self.request.user.is_authenticated or self.request.user.role not in ['teacher', 'admin']:
            raise PermissionDenied('Only teachers or administrators can create assessments.')
        serializer.save()


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.select_related('assessment').all()
    serializer_class = QuestionSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.role == 'teacher':
            return Question.objects.filter(assessment__course__teacher=user)
        if user.is_authenticated and user.role == 'admin':
            return Question.objects.all()
        return Question.objects.filter(assessment__is_published=True)


class ChoiceViewSet(viewsets.ModelViewSet):
    queryset = Choice.objects.select_related('question').all()
    serializer_class = ChoiceSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.role in ['teacher', 'admin']:
            return Choice.objects.all()
        return Choice.objects.filter(question__assessment__is_published=True)


class SubmissionViewSet(viewsets.ModelViewSet):
    queryset = Submission.objects.select_related('assessment', 'student').all()
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return SubmissionCreateSerializer
        if self.action in ['retrieve']:
            return SubmissionDetailSerializer
        return SubmissionListSerializer

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return Submission.objects.all()
        if user.role == 'teacher':
            return Submission.objects.filter(assessment__course__teacher=user)
        return Submission.objects.filter(student=user)

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def grade(self, request, pk=None):
        submission = self.get_object()
        if request.user.role != 'admin' and request.user != submission.assessment.course.teacher:
            raise PermissionDenied('Only the assessment teacher or admin can grade this submission.')

        serializer = SubmissionGradeSerializer(instance=submission, data=request.data)
        serializer.is_valid(raise_exception=True)
        submission.score = serializer.validated_data['score']
        submission.feedback = serializer.validated_data.get('feedback', submission.feedback)
        submission.is_graded = True
        submission.graded_by = request.user
        submission.save()
        return Response(SubmissionDetailSerializer(submission).data)


class QuizAnswerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = QuizAnswer.objects.select_related('question', 'selected_choice').all()
    serializer_class = QuizAnswerSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated and user.role == 'admin':
            return QuizAnswer.objects.all()
        if user.is_authenticated and user.role == 'teacher':
            return QuizAnswer.objects.filter(submission__assessment__course__teacher=user)
        return QuizAnswer.objects.none()
