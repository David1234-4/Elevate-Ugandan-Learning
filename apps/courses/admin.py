from django.contrib import admin
from .models import Subject, Course, Module, Lesson, LessonResource, LessonPlan, StudentSubjectSubscription

admin.site.register(Subject)
admin.site.register(Course)
admin.site.register(Module)
admin.site.register(Lesson)
admin.site.register(LessonResource)
admin.site.register(LessonPlan)
admin.site.register(StudentSubjectSubscription)
