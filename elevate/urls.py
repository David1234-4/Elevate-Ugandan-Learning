from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.accounts.urls.landing')),
    path('auth/', include('apps.accounts.urls.auth')),
    path('oauth/', include('social_django.urls', namespace='social')),
    path('dashboard/', include('apps.accounts.urls.dashboard')),
    path('courses/', include('apps.courses.urls')),
    path('assessments/', include('apps.assessments.urls')),
    path('appointments/', include('apps.appointments.urls')),
    path('billing/', include('apps.billing.urls')),
    path('notifications/', include('apps.notifications.urls')),
    path('chat/', include('apps.chat.urls')),
    path('api/', include('apps.accounts.urls.api')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Custom error handlers
handler403 = 'apps.accounts.views.auth_views.error_403'
handler404 = 'apps.accounts.views.auth_views.error_404'
handler500 = 'apps.accounts.views.auth_views.error_500'
