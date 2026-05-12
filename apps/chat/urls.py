from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.chat_list, name='list'),
    path('<uuid:room_id>/', views.chat_room, name='room'),
]
