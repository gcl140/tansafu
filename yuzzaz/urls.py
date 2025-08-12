from django.urls import path
from . import views


urlpatterns = [
    path('register/', views.register, name='register'),
    path('homepage/', views.homepage, name='homepage'),
    # path('in tern_dashboard/', views.intern_dashboard, name='intern_dashboard'),
    # path('juniors_dashboard/', views.juniors_dashboard, name='juniors_dashboard'),
    path('seniors_dashboard/', views.seniors_dashboard, name='seniors_dashboard'),
    # path('', views.homepage, name='homepage'),
    path('', views.login, name='homepage'),
    path('login/', views.login, name='login'),
    path('activate/<uidb64>/<token>/', views.activate, name='activate'),
    path('logout/', views.logout, name='logout'),
    path('notification/mark-read/<int:notification_id>/', views.mark_notification_read, name='mark_notification_read'),
    path('calendar/events/', views.get_calendar_events, name='get_calendar_events'),
    path('profile/', views.profile, name='profile'),
    path('settings/', views.settings, name='settings'),
    path('assignments/', views.assignments, name='assignments'),    
    path('resources/', views.resources, name='resources'),    
    path('add_event/', views.add_event, name='add_event'),
    path('kuku/', views.calendar_view, name='kuku'),
    path('resources/upload/', views.upload_resource, name='upload_resource'),
    path('resources/delete/<int:resource_id>/', views.delete_resource, name='delete_resource'),
    path('resources/<int:resource_id>/', views.resource_detail, name='resource_detail'),
    path('resources/search/', views.search_resource, name='search_resource'),
    path('resources/<int:resource_id>/favorite/', views.toggle_favorite, name='toggle_favorite'),


    # path('calendar/eventss/', views.calendar_modal_view, name='calendar_events'),

    path('api/eventss/', views.events_by_date, name='events_by_date'),
    path('api/events/', views.api_events, name='calendar_events'),
    path('calendar/add/', views.add_event_view, name='add_event'),
    path('calendar/delete/<int:event_id>/', views.delete_event_view, name='delete_event'),
    
    path('notifications/', views.fetch_notifications, name='fetch_notifications'),
    path('notifications/<int:notification_id>/read/', views.mark_notification_as_read, name='mark_notification_read'),
    path('notifications/mark-all-read/', views.mark_all_notifications_as_read, name='mark_all_notifications_read'),


]
