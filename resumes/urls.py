from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Resume CRUD
    path('resume/new/', views.resume_create, name='resume_create'),
    path('resume/<int:resume_id>/edit/', views.resume_edit, name='resume_edit'),
    path('resume/<int:resume_id>/preview/', views.resume_preview, name='resume_preview'),
    path('resume/<int:resume_id>/delete/', views.resume_delete, name='resume_delete'),
    
    # Template Management
    path('resume/<int:resume_id>/template/', views.template_select, name='template_select'),
    
    # PDF Export
    path('resume/<int:resume_id>/download/', views.download_pdf, name='download_pdf'),
    
    # AI Enhancement API
    path('api/enhance/', views.enhance_description, name='enhance_description'),
    
    # Public Sharing
    path('public/<str:shareable_link>/', views.public_view, name='public_view'),

    path('debug-templates/', views.debug_templates, name='debug_templates'),

    path('api/enhance/', views.enhance_api, name='enhance_api'),
]