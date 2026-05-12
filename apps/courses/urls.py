from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    path('', views.course_list, name='list'),
    path('create/', views.course_create, name='create'),
    path('<slug:slug>/', views.course_detail, name='detail'),
    path('<slug:slug>/edit/', views.course_edit, name='edit'),
    path('<slug:slug>/lesson/add/', views.lesson_add, name='lesson_add'),
    path('lesson/<uuid:lesson_id>/', views.lesson_view, name='lesson_view'),
    path('lesson/<uuid:lesson_id>/resource/add/', views.resource_add, name='resource_add'),
    path('<slug:slug>/lesson-plans/', views.lesson_plans, name='lesson_plans'),
    path('<slug:slug>/lesson-plans/create/', views.lesson_plan_create, name='lesson_plan_create'),
    path('subjects/', views.subjects_list, name='subjects'),
    path('subjects/<int:subject_id>/subscribe/', views.subject_subscribe, name='subscribe'),
]
