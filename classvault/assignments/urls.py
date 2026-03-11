from django.urls import path
from .views import assignment_create, assignment_list, enter_marks, my_marks, submission_list, submit_assignment

urlpatterns = [
    path('', assignment_list, name='assignment-list'),
    path('create/', assignment_create, name='assignment-create'),
    path('<int:pk>/submit/', submit_assignment, name='assignment-submit'),
    path('submissions/', submission_list, name='submission-list'),
    path('submissions/<int:submission_id>/marks/', enter_marks, name='enter-marks'),
    path('my-marks/', my_marks, name='my-marks'),
]
