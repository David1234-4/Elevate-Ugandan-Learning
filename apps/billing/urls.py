from django.urls import path
from . import views

app_name = 'billing'

urlpatterns = [
    path('', views.subscription_plans, name='plans'),
    path('subscribe/', views.teacher_subscribe, name='subscribe'),
    path('subscribe/subject/<int:subject_id>/', views.student_subscribe, name='student_subscribe'),
    path('payment/<uuid:transaction_id>/', views.payment_status, name='payment_status'),
    path('history/', views.billing_history, name='history'),
]
