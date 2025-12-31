from django.urls import path
from . import views

app_name = 'candidate'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('upload-resume/', views.upload_resume, name='upload_resume'),
    path('interview-mode/', views.interview_mode, name='interview_mode'),
    path('start-interview/<int:interview_id>/', views.start_interview, name='start_interview'),
    path('generate-questions/<int:interview_id>/', views.generate_questions, name='generate_questions'),
    path('interview/<int:interview_id>/evaluate/', views.evaluate_interview_answer, name='evaluate_answer'),
    path('interview/<int:interview_id>/save-results/', views.save_interview_results, name='save_results'),
    path('results/<int:interview_id>/', views.interview_results, name='results'),
    path('recommendations/', views.recommendations_list, name='recommendations'),
    path('complete-recommendation/<int:recommendation_id>/', views.complete_recommendation, name='complete_recommendation'),
    path('interview-history/', views.interview_history, name='interview_history'),
]