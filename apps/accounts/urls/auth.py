from django.urls import path
from apps.accounts.views.auth_views import (
    login_view, logout_view, register_student, register_teacher,
    verify_email, password_reset_request, password_reset_confirm, lockout_view
)

app_name = 'auth'

urlpatterns = [
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/student/', register_student, name='register_student'),
    path('register/teacher/', register_teacher, name='register_teacher'),
    path('verify/<str:token>/', verify_email, name='verify_email'),
    path('password-reset/', password_reset_request, name='password_reset_request'),
    path('password-reset/<str:token>/', password_reset_confirm, name='password_reset_confirm'),
    path('lockout/', lockout_view, name='lockout'),
]
