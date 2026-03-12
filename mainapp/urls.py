from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('resume_upload/', views.resume_upload, name='resume_upload'),
    path('select_role/', views.select_role, name='select_role'),
    path('create_custom_interview/', views.create_custom_interview, name='create_custom_interview'),
    path('generate_questions/', views.generate_questions, name='generate_questions'),
    path('pre_interview_check/', views.pre_interview_check, name='pre_interview_check'),
    path('start_aptitude/', views.start_aptitude, name='start_aptitude'),
    path('start_technical/', views.start_technical, name='start_technical'),
    path('start_hr/', views.start_hr, name='start_hr'),
    path('evaluate_answers/', views.evaluate_answers, name='evaluate_answers'),
    path('results/', views.results, name='results'),
    path('profile/', views.profile, name='profile'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
]
