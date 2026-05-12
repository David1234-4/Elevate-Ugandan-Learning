from django.urls import path
from . import views

app_name = 'appointments'

urlpatterns = [
    path('', views.appointment_list, name='list'),
    path('request/<uuid:teacher_id>/', views.appointment_request, name='request'),
    path('<uuid:appointment_id>/', views.appointment_detail, name='detail'),
    path('availability/', views.manage_availability, name='availability'),
]
