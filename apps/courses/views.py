from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.text import slugify
from urllib.parse import urlparse, parse_qs
from .models import Course, Module, Lesson, LessonResource, Subject, StudentSubjectSubscription, LessonPlan, LessonProgress
from .forms import CourseForm, LessonForm, ModuleForm, ResourceForm, LessonPlanForm
from apps.accounts.models import Enrollment
import random, string


@login_required
def course_list(request):
    if request.user.is_teacher:
        courses = Course.objects.filter(teacher=request.user)
    elif request.user.is_student:
        teachers = Enrollment.objects.filter(student=request.user, status='approved').values_list('teacher', flat=True)
        courses = Course.objects.filter(teacher__in=teachers, is_published=True)
    else:
        courses = Course.objects.filter(is_published=True)
    return render(request, 'courses/list.html', {'courses': courses, 'page_title': 'Courses'})


@login_required
def course_create(request):
    if not request.user.is_teacher:
        messages.error(request, 'Only teachers can create courses.')
        return redirect('dashboard:home')
    if not request.user.teacher_profile.subscription_active:
        messages.warning(request, 'You need an active subscription to create courses.')
        return redirect('billing:subscribe')

    form = CourseForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        course = form.save(commit=False)
        course.teacher = request.user
        course.save()
        messages.success(request, f'Course "{course.title}" created!')
        return redirect('courses:detail', slug=course.slug)
    return render(request, 'courses/create.html', {'form': form, 'page_title': 'Create Course'})


@login_required
def course_detail(request, slug):
    course = get_object_or_404(Course, slug=slug)
    is_owner = course.teacher == request.user
    is_enrolled = False
    if request.user.is_student:
        is_enrolled = Enrollment.objects.filter(student=request.user, teacher=course.teacher, status='approved').exists()
    modules = course.modules.prefetch_related('lessons').all()
    return render(request, 'courses/detail.html', {
        'course': course, 'modules': modules,
        'is_owner': is_owner, 'is_enrolled': is_enrolled,
        'page_title': course.title,
    })


@login_required
def course_edit(request, slug):
    course = get_object_or_404(Course, slug=slug, teacher=request.user)
    form = CourseForm(request.POST or None, request.FILES or None, instance=course)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Course updated!')
        return redirect('courses:detail', slug=course.slug)
    return render(request, 'courses/edit.html', {'form': form, 'course': course, 'page_title': 'Edit Course'})


@login_required
def lesson_add(request, slug):
    course = get_object_or_404(Course, slug=slug, teacher=request.user)
    module_id = request.GET.get('module')
    module = None
    if module_id:
        module = get_object_or_404(Module, id=module_id, course=course)

    module_form = ModuleForm(prefix='module')
    lesson_form = LessonForm(prefix='lesson')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add_module':
            module_form = ModuleForm(request.POST, prefix='module')
            if module_form.is_valid():
                mod = module_form.save(commit=False)
                mod.course = course
                mod.save()
                messages.success(request, 'Module added!')
                return redirect('courses:lesson_add', slug=slug)
        elif action == 'add_lesson':
            lesson_form = LessonForm(request.POST, request.FILES, prefix='lesson')
            if lesson_form.is_valid():
                lesson = lesson_form.save(commit=False)
                lesson.module = module
                lesson.save()
                messages.success(request, 'Lesson added!')
                return redirect('courses:detail', slug=slug)

    return render(request, 'courses/lesson_add.html', {
        'course': course, 'module': module,
        'module_form': module_form, 'lesson_form': lesson_form,
        'page_title': 'Add Lesson',
    })


@login_required
def lesson_view(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    course = lesson.course
    is_owner = course.teacher == request.user
    is_enrolled = Enrollment.objects.filter(student=request.user, teacher=course.teacher, status='approved').exists() if request.user.is_student else False

    if not is_owner and not is_enrolled and not lesson.is_free_preview:
        messages.warning(request, 'You must be enrolled to access this lesson.')
        return redirect('courses:detail', slug=course.slug)

    if request.user.is_student:
        progress, _ = LessonProgress.objects.get_or_create(student=request.user, lesson=lesson)
        if not progress.is_completed:
            progress.is_completed = True
            from django.utils import timezone
            progress.completed_at = timezone.now()
            progress.save()

    resources = lesson.resources.all()

    video_src = None
    if lesson.video_url:
        url = lesson.video_url.strip()
        if 'youtu.be' in url:
            video_id = url.rstrip('/').split('/')[-1].split('?')[0]
            video_src = f'https://www.youtube.com/embed/{video_id}'
        elif 'youtube.com' in url:
            if 'watch?v=' in url:
                video_src = url.replace('watch?v=', 'embed/')
            else:
                parsed = urlparse(url)
                query = parse_qs(parsed.query)
                video_id = query.get('v', [None])[0]
                if video_id:
                    video_src = f'https://www.youtube.com/embed/{video_id}'
                else:
                    video_src = url
        elif 'vimeo' in url:
            video_id = url.rstrip('/').split('/')[-1].split('?')[0]
            video_src = f'https://player.vimeo.com/video/{video_id}'
        else:
            video_src = url

    return render(request, 'courses/lesson_view.html', {
        'lesson': lesson, 'course': course,
        'resources': resources, 'is_owner': is_owner,
        'video_src': video_src,
        'page_title': lesson.title,
    })


@login_required
def resource_add(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id, module__course__teacher=request.user)
    form = ResourceForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        resource = form.save(commit=False)
        resource.lesson = lesson
        resource.save()
        messages.success(request, 'Resource uploaded!')
        return redirect('courses:lesson_view', lesson_id=lesson_id)
    return render(request, 'courses/resource_add.html', {'form': form, 'lesson': lesson})


@login_required
def lesson_plans(request, slug):
    course = get_object_or_404(Course, slug=slug, teacher=request.user)
    plans = course.lesson_plans.all()
    return render(request, 'courses/lesson_plans.html', {'course': course, 'plans': plans, 'page_title': 'Lesson Plans'})


@login_required
def lesson_plan_create(request, slug):
    course = get_object_or_404(Course, slug=slug, teacher=request.user)
    form = LessonPlanForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        plan = form.save(commit=False)
        plan.course = course
        plan.teacher = request.user
        plan.save()
        messages.success(request, 'Lesson plan created!')
        return redirect('courses:lesson_plans', slug=slug)
    return render(request, 'courses/lesson_plan_create.html', {'form': form, 'course': course})


@login_required
def subjects_list(request):
    subjects = Subject.objects.filter(is_active=True)
    my_subscriptions = []
    if request.user.is_student:
        my_subscriptions = StudentSubjectSubscription.objects.filter(
            student=request.user, is_active=True
        ).values_list('subject_id', flat=True)
    return render(request, 'courses/subjects.html', {
        'subjects': subjects, 'my_subscriptions': my_subscriptions, 'page_title': 'Subjects'
    })


@login_required
def subject_subscribe(request, subject_id):
    if not request.user.is_student:
        messages.error(request, 'Only students can subscribe to subjects.')
        return redirect('courses:subjects')
    subject = get_object_or_404(Subject, id=subject_id, is_active=True)
    existing = StudentSubjectSubscription.objects.filter(student=request.user, subject=subject).first()
    if existing and existing.is_active:
        messages.info(request, f'You are already subscribed to {subject.name}.')
        return redirect('billing:student_subscribe', subject_id=subject_id)
    return redirect('billing:student_subscribe', subject_id=subject_id)
