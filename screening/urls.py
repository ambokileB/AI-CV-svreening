from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    # Web Pages
    path('', views.home_page, name='home'),
    path('upload/', views.upload_cv, name='upload_cv'),
    path('candidates/', views.candidate_list, name='candidate_list'),
    path('candidates/<int:candidate_id>/', views.candidate_detail, name='candidate_detail'),
    path('jobs/', views.job_list, name='job_list'),
    path('jobs/create/', views.create_job, name='create_job'),
    path('jobs/toggle/<int:job_id>/', views.toggle_job, name='toggle_job'),
    path('jobs/delete/<int:job_id>/', views.delete_job, name='delete_job'),
    path('api/docs/', views.api_docs, name='api_docs'),  # ← ADD THIS LINE
    
    # API Endpoints
    path('api/', views.api_root, name='api_root'),
    path('api/screen/', views.api_screen_cv, name='api_screen_cv'),
    path('api/candidates/', views.api_get_candidates, name='api_get_candidates'),
    path('api/candidates/<int:candidate_id>/', views.api_get_candidate, name='api_get_candidate'),
    path('api/jobs/', views.api_get_jobs, name='api_get_jobs'),
    path('api/stats/', views.api_get_stats, name='api_get_stats'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)