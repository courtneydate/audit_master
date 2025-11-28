from django.urls import path
from . import views

urlpatterns = [
    path('', views.audit_list_view, name='audit_list'),
    path('<int:pk>/', views.audit_detail_view, name='audit_detail'),
    path('create/', views.audit_create_view, name='audit_create'),
    path('<int:pk>/edit/', views.audit_edit_view, name='audit_edit'),
    path('templates/', views.form_template_list_view, name='form_template_list'),
    path('templates/create/', views.form_template_create_view, name='form_template_create'),
    path('templates/<int:pk>/edit/', views.form_template_edit_view, name='form_template_edit'),
]
