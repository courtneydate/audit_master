from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('admin/dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('field/dashboard/', views.field_dashboard_view, name='field_dashboard'),
    path('client/dashboard/', views.client_dashboard_view, name='client_dashboard'),
]
