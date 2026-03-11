from django.urls import path
from .views import note_create, note_delete, note_edit, note_list

urlpatterns = [
    path('', note_list, name='note-list'),
    path('create/', note_create, name='note-create'),
    path('<int:pk>/edit/', note_edit, name='note-edit'),
    path('<int:pk>/delete/', note_delete, name='note-delete'),
]
