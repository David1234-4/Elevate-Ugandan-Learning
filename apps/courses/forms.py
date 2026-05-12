from django import forms
from .models import Course, Module, Lesson, LessonResource, LessonPlan


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['subject', 'title', 'description', 'level', 'thumbnail', 'intro_video_url', 'is_published']
        widgets = {
            'subject': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Course Title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'level': forms.Select(attrs={'class': 'form-select'}),
            'thumbnail': forms.FileInput(attrs={'class': 'form-control'}),
            'intro_video_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://youtube.com/...'}),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ModuleForm(forms.ModelForm):
    class Meta:
        model = Module
        fields = ['title', 'description', 'order']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Module Title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['title', 'lesson_type', 'description', 'content', 'video_url',
                  'video_file', 'duration_minutes', 'order', 'scheduled_at',
                  'meeting_link', 'is_free_preview', 'status']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Lesson Title'}),
            'lesson_type': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 6}),
            'video_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'YouTube/Vimeo URL'}),
            'video_file': forms.FileInput(attrs={'class': 'form-control'}),
            'duration_minutes': forms.NumberInput(attrs={'class': 'form-control'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'scheduled_at': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'meeting_link': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'Zoom/Google Meet link'}),
            'is_free_preview': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class ResourceForm(forms.ModelForm):
    class Meta:
        model = LessonResource
        fields = ['title', 'file']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Resource Title'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
        }


class LessonPlanForm(forms.ModelForm):
    class Meta:
        model = LessonPlan
        fields = ['title', 'objectives', 'introduction', 'main_content',
                  'activities', 'assessment_plan', 'resources_needed', 'duration_minutes']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'objectives': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'introduction': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'main_content': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
            'activities': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'assessment_plan': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'resources_needed': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'duration_minutes': forms.NumberInput(attrs={'class': 'form-control'}),
        }
