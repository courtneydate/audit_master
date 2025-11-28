from django.urls import path
from . import views

urlpatterns = [
    path('', views.client_list_view, name='client_list'),
    path('<int:pk>/', views.client_detail_view, name='client_detail'),
    path('<int:client_pk>/locations/', views.location_list_view, name='location_list'),
    path('<int:client_pk>/equipment/', views.equipment_list_view, name='equipment_list'),
    path('api/<int:client_pk>/locations/', views.get_client_locations_json, name='api_client_locations'),
]
