from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_home, name='chat_home'),
    path('room/<int:room_id>/', views.chat_room, name='chat_room'),
    path('room/<int:room_id>/send/', views.send_message, name='send_message'),
    path('room/<int:room_id>/messages/', views.get_messages, name='get_messages'),
    # path('create/', views.create_chat_room, name='create_chat_room'),
    path('create/', views.create_room, name='create_room'),
    path('get_or_create_chat_room/<int:user_id>/', views.get_or_create_chat_room, name='get_or_create_chat_room')
    ]
