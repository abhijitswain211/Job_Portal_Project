from django.urls import path
from . import views

app_name = 'jobs'

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('jobs/', views.job_list, name='job_list'),
    path('jobs/<int:job_id>/', views.job_detail, name='job_detail'),
    path('post-job/', views.post_job, name='post_job'),
    path('apply/<int:job_id>/', views.apply_job, name='apply_job'),
    path('recruiter/candidates/', views.candidate_list, name='candidate_list'),
    path('chat/<int:user_id>/', views.chat_window, name='chat_window'),
    path('ajax/send/', views.ajax_send_message, name='ajax_send_message'),
    path('ajax/get/', views.ajax_get_messages, name='ajax_get_messages'),
]
