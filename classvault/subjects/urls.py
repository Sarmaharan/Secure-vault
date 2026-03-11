from django.urls import path
from .views import subject_create, subject_delete, subject_edit, subject_list

urlpatterns = [
    path('', subject_list, name='subject-list'),
    path('create/', subject_create, name='subject-create'),
    path('<int:pk>/edit/', subject_edit, name='subject-edit'),
    path('<int:pk>/delete/', subject_delete, name='subject-delete'),
]
