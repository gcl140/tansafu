from django.urls import path
from . import views

# app_name = 'alumni'

urlpatterns = [
    path('', views.ProfileListView.as_view(), name='profile_list'),
    path('profile/create/', views.profile_create, name='profile_create'),
    path('profile/update/', views.profile_update, name='profile_update'),
    path('profile/<int:pk>/', views.ProfileDetailView.as_view(), name='profile_detail'),
    path('gallery/add/', views.gallery_image_create, name='gallery_image_create'),
    path('gallery/<int:image_id>/delete/', views.delete_gallery_image, name='gallery_image_delete'),
    path('inspire-story/add/', views.inspire_story_create, name='inspire_story_create'),
    path('inspire-stories/', views.InspireStoryListView.as_view(), name='inspire_story_list'),
    # path('inspire-stories/', views.inspire_story_list, name='inspire_story_list'),

    path('inspire-story/<int:story_id>/delete/', views.delete_story, name='inspire_story_delete'),
    path('inspire-story/<int:pk>/edit/', views.inspire_story_update, name='inspire_story_update'),


] 