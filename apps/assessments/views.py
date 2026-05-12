from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Assessment, Submission
from apps.courses.models import Course


@login_required
def assessment_list(request):
    if request.user.is_teacher:
        assessments = Assessment.objects.filter(course__teacher=request.user)
    else:
        from apps.accounts.models import Enrollment
        teachers = Enrollment.objects.filter(student=request.user, status='approved').values_list('teacher', flat=True)
        assessments = Assessment.objects.filter(course__teacher__in=teachers, is_published=True)
    return render(request, 'assessments/list.html', {'assessments': assessments, 'page_title': 'Assessments'})


@login_required
def assessment_create(request, course_slug):
    course = get_object_or_404(Course, slug=course_slug, teacher=request.user)
    if request.method == 'POST':
        Assessment.objects.create(
            course=course,
            title=request.POST.get('title'),
            description=request.POST.get('description', ''),
            assessment_type=request.POST.get('assessment_type', 'assignment'),
            max_score=request.POST.get('max_score', 100),
            instructions=request.POST.get('instructions', ''),
            is_published=bool(request.POST.get('is_published')),
            due_date=request.POST.get('due_date') or None,
        )
        messages.success(request, 'Assessment created!')
        return redirect('assessments:list')
    return render(request, 'assessments/create.html', {'course': course, 'page_title': 'Create Assessment'})


@login_required
def assessment_detail(request, assessment_id):
    assessment = get_object_or_404(Assessment, id=assessment_id)
    is_teacher = assessment.course.teacher == request.user
    submission = None
    if request.user.is_student:
        submission = Submission.objects.filter(assessment=assessment, student=request.user).first()
    submissions = assessment.submissions.select_related('student').all() if is_teacher else []
    return render(request, 'assessments/detail.html', {
        'assessment': assessment, 'is_teacher': is_teacher,
        'submission': submission, 'submissions': submissions,
        'page_title': assessment.title,
    })


@login_required
def submit_assessment(request, assessment_id):
    assessment = get_object_or_404(Assessment, id=assessment_id, is_published=True)
    if not request.user.is_student:
        return redirect('assessments:detail', assessment_id=assessment_id)

    if Submission.objects.filter(assessment=assessment, student=request.user).exists():
        messages.warning(request, 'You have already submitted this assessment.')
        return redirect('assessments:detail', assessment_id=assessment_id)

    if request.method == 'POST':
        sub = Submission.objects.create(
            assessment=assessment,
            student=request.user,
            text_answer=request.POST.get('text_answer', ''),
            file=request.FILES.get('file'),
            status='late' if assessment.due_date and timezone.now() > assessment.due_date else 'submitted',
        )
        messages.success(request, 'Assignment submitted successfully!')
        return redirect('assessments:detail', assessment_id=assessment_id)

    return render(request, 'assessments/submit.html', {'assessment': assessment, 'page_title': 'Submit Assessment'})


@login_required
def grade_submission(request, submission_id):
    submission = get_object_or_404(Submission, id=submission_id)
    if submission.assessment.course.teacher != request.user:
        messages.error(request, 'Access denied.')
        return redirect('assessments:list')

    if request.method == 'POST':
        submission.score = request.POST.get('score')
        submission.feedback = request.POST.get('feedback', '')
        submission.is_graded = True
        submission.graded_at = timezone.now()
        submission.graded_by = request.user
        submission.status = 'graded'
        submission.save()
        messages.success(request, f'Submission graded — {submission.score}/{submission.assessment.max_score}')
        return redirect('assessments:detail', assessment_id=submission.assessment.id)

    return render(request, 'assessments/grade.html', {'submission': submission, 'page_title': 'Grade Submission'})
