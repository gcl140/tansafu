from django.urls import path
from . import views

# app_name = 'staff'

urlpatterns = [
    path('staff_dashboard/', views.staff_dashboard, name='staff_dashboard'),
    path('questions/', views.question_management, name='questions'),
    path('questions/add-choice/', views.add_question_choice, name='add_choice'),
    # path('create/', views.create_assignment, name='create_assignment'),

    path('assignments/new/', views.create_or_edit_assignment, name='create_assignment'),
    path('assignments/<int:assignment_id>/edit/', views.create_or_edit_assignment, name='edit_assignment'),

    path('assignments_view/', views.assignments_view, name='assignments_view'),
    path('assignment_detail/<int:assignment_id>/', views.assignment_detail, name='assignment_detail'),
    # path('resources/', views.resource_management, name='resources'),
    path('assignments/<int:assignment_id>/answer/', views.answer_assignment, name='answer_assignment'),

]