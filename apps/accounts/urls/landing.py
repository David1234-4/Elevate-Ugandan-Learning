from django.urls import path
from apps.accounts.views.landing_views import (
    landing_home, teachers_list, teacher_public_profile,
    apply_enrollment, contact_view, about_view
)

app_name = 'landing'

urlpatterns = [
    path('', landing_home, name='home'),
    path('teachers/', teachers_list, name='teachers'),
    path('teachers/<uuid:teacher_id>/', teacher_public_profile, name='teacher_profile'),
    path('teachers/<uuid:teacher_id>/apply/', apply_enrollment, name='apply'),
    path('contact/', contact_view, name='contact'),
    path('about/', about_view, name='about'),
]
