from django.urls import path
from . import views

urlpatterns = [
    path('', views.sat_dashboard, name='cohort_dashboard'),
    path('sat/dashboard/', views.sat_dashboard, name='sat_dashboard'),
    # path('app_dashboard/', views.app_dashboard, name='app_dashboard'),
    path('app_dashboard/', views.preview_application_view, name='app_dashboard'),
    path('sat/test/<int:test_id>/', views.take_sat_test, name='take_sat_test'),
    path('sat/test/<int:test_id>/resume/', views.resume_sat_test, name='resume_test'),
    path('sat/test/<int:test_id>/results/', views.test_results, name='test_results'),
    path('sat/test/<int:test_id>/question/<int:question_number>/', views.sat_question, name='sat_question'),
    path('sat/test/<int:test_id>/submit/', views.submit_answer, name='submit_answer'),
    path('sat/test/<int:test_id>/review/', views.review_sat_test, name='review_sat_test'),

    # Application flow URLs in order
    path('general-info/', views.general_info_view, name='general_info_view'),
    path('school-info/', views.school_info_view, name='school_info_view'),
    # path('major-info/', views.major_info_view, name='major_info_view'),
    path('activities-info/', views.activities_info_view, name='activities_info_view'),
    path('distinctions-info/', views.distinctions_info_view, name='distinctions_info_view'),
    path('academic-reports-info/', views.academic_reports_info_view, name='academic_reports_info_view'),
    path('academic-info/', views.academic_info_view, name='academic_info_view'),
    path('test-scores-info/', views.test_scores_info_view, name='test_scores_info_view'),
    path('career-info/', views.career_info_view, name='career_info_view'),
    path('writing-info/', views.writing_form_view, name='writing_form_view'),
    path('additional-info/', views.additional_info_form_view, name='additional_info_form_view'),
    path('recommendations/', views.recommendations_form_view, name='recommendations_form_view'),
    path('documents/', views.documents_form_view, name='documents_form_view'),
]

