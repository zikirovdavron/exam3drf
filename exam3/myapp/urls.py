from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register),
    path('login/', views.login),
    path('logout/', views.logout),

    path('projects/', views.project_list_create),
    path('projects/<int:pk>/', views.project_detail),
    path('projects/<int:pk>/restore/', views.project_restore),

    path('projects/<int:project_id>/tasks/', views.task_list_create),
    path('projects/<int:project_id>/tasks/<int:pk>/', views.task_detail),
    path('tasks/<int:pk>/restore/', views.task_restore),
]
