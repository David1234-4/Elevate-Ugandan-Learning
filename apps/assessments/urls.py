from django.urls import path
from . import views

app_name = 'assessments'

urlpatterns = [
    path('', views.assessment_list, name='list'),
    path('create/<slug:course_slug>/', views.assessment_create, name='create'),
    path('<uuid:assessment_id>/', views.assessment_detail, name='detail'),
    path('<uuid:assessment_id>/submit/', views.submit_assessment, name='submit'),
    path('submission/<uuid:submission_id>/grade/', views.grade_submission, name='grade'),
]
