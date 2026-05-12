from django.contrib import admin
from .models import Assessment, Question, Choice, Submission
admin.site.register(Assessment)
admin.site.register(Question)
admin.site.register(Submission)
