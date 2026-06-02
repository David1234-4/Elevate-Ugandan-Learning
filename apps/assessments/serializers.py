from rest_framework import serializers
from apps.assessments.models import (
    Assessment, Question, Choice, Submission, QuizAnswer
)


class ChoiceSerializer(serializers.ModelSerializer):
    """Serializer for Choice model"""
    class Meta:
        model = Choice
        fields = ['id', 'question', 'text', 'is_correct', 'order']
        read_only_fields = ['id', 'question']


class QuestionSerializer(serializers.ModelSerializer):
    """Serializer for Question model"""
    choices = ChoiceSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = [
            'id', 'assessment', 'text', 'question_type', 'points',
            'order', 'explanation', 'choices'
        ]
        read_only_fields = ['id', 'assessment']


class AssessmentListSerializer(serializers.ModelSerializer):
    """Serializer for Assessment list view"""
    course_title = serializers.CharField(source='course.title', read_only=True)

    class Meta:
        model = Assessment
        fields = [
            'id', 'course', 'course_title', 'title', 'description',
            'assessment_type', 'due_date', 'max_score', 'is_published',
            'allow_late', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class AssessmentDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for Assessment model"""
    questions = QuestionSerializer(many=True, read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    student_submission = serializers.SerializerMethodField()

    class Meta:
        model = Assessment
        fields = [
            'id', 'course', 'course_title', 'title', 'description',
            'assessment_type', 'due_date', 'max_score', 'is_published',
            'allow_late', 'instructions', 'attachment', 'questions',
            'student_submission', 'created_at'
        ]
        read_only_fields = [
            'id', 'course', 'questions', 'student_submission', 'created_at'
        ]

    def get_student_submission(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            try:
                submission = obj.submissions.get(student=request.user)
                return SubmissionDetailSerializer(submission).data
            except:
                return None
        return None


class QuizAnswerSerializer(serializers.ModelSerializer):
    """Serializer for QuizAnswer model"""
    question_text = serializers.CharField(source='question.text', read_only=True)
    selected_choice_text = serializers.CharField(
        source='selected_choice.text',
        read_only=True
    )

    class Meta:
        model = QuizAnswer
        fields = [
            'id', 'submission', 'question', 'question_text', 'selected_choice',
            'selected_choice_text', 'text_answer', 'is_correct'
        ]
        read_only_fields = ['id', 'submission', 'is_correct']


class SubmissionListSerializer(serializers.ModelSerializer):
    """Serializer for Submission list view"""
    assessment_title = serializers.CharField(
        source='assessment.title',
        read_only=True
    )
    student_name = serializers.CharField(
        source='student.get_full_name',
        read_only=True
    )

    class Meta:
        model = Submission
        fields = [
            'id', 'assessment', 'assessment_title', 'student', 'student_name',
            'status', 'submitted_at', 'score', 'is_graded', 'graded_at'
        ]
        read_only_fields = [
            'id', 'student', 'submitted_at', 'score', 'is_graded', 'graded_at'
        ]


class SubmissionDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for Submission model"""
    quiz_answers = QuizAnswerSerializer(many=True, read_only=True)
    assessment_title = serializers.CharField(
        source='assessment.title',
        read_only=True
    )
    assessment_max_score = serializers.IntegerField(
        source='assessment.max_score',
        read_only=True
    )
    graded_by_name = serializers.CharField(
        source='graded_by.get_full_name',
        read_only=True
    )

    class Meta:
        model = Submission
        fields = [
            'id', 'assessment', 'assessment_title', 'assessment_max_score',
            'student', 'status', 'submitted_at', 'file', 'text_answer',
            'score', 'feedback', 'is_graded', 'graded_at', 'graded_by',
            'graded_by_name', 'quiz_answers'
        ]
        read_only_fields = [
            'id', 'student', 'submitted_at', 'score', 'feedback',
            'is_graded', 'graded_at', 'graded_by', 'quiz_answers'
        ]


class SubmissionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Submission"""
    quiz_answers_data = serializers.ListField(
        child=serializers.JSONField(),
        write_only=True,
        required=False
    )

    class Meta:
        model = Submission
        fields = [
            'assessment', 'file', 'text_answer', 'quiz_answers_data'
        ]

    def create(self, validated_data):
        quiz_answers_data = validated_data.pop('quiz_answers_data', [])
        submission = Submission.objects.create(
            student=self.context['request'].user,
            **validated_data
        )

        # Create quiz answers if provided
        for answer_data in quiz_answers_data:
            QuizAnswer.objects.create(
                submission=submission,
                **answer_data
            )

        return submission


class SubmissionGradeSerializer(serializers.Serializer):
    """Serializer for grading Submission"""
    score = serializers.IntegerField(min_value=0)
    feedback = serializers.CharField(required=False, allow_blank=True)

    def validate_score(self, value):
        submission = self.instance
        if value > submission.assessment.max_score:
            raise serializers.ValidationError(
                f"Score cannot exceed maximum score of {submission.assessment.max_score}"
            )
        return value
