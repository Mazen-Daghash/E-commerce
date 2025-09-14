from django.urls import path
from . import views

app_name = 'tech_landing'  # Separate namespace for tech landing pages

urlpatterns = [
    path('', views.tech_landing, name='home'),
    path('solutions/', views.tech_solutions, name='solutions'),
    # Add more tech-related URLs here as needed
]
