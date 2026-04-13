from django.urls import path
from . import views

app_name = 'analyzer'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('upload/', views.upload_resume, name='upload'),
    path('results/<int:result_id>/', views.results_view, name='results'),
    path('download-optimized/<int:result_id>/', views.download_optimized_resume, name='download_optimized'),
]
