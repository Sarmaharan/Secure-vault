from django.urls import path
from .views import (
    CustomLoginView,
    admin_dashboard,
    create_user,
    register_view,
    dashboard_redirect,
    delete_user,
    edit_user,
    logout_view,
    manage_users,
    student_dashboard,
    teacher_dashboard,
)

urlpatterns = [
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', logout_view, name='logout'),
    path('register/', register_view, name='register'),
    path('dashboard/', dashboard_redirect, name='dashboard'),
    path('admin/dashboard/', admin_dashboard, name='admin-dashboard'),
    path('admin/users/', manage_users, name='manage-users'),
    path('admin/users/create/', create_user, name='create-user'),
    path('admin/users/<int:pk>/edit/', edit_user, name='edit-user'),
    path('admin/users/<int:pk>/delete/', delete_user, name='delete-user'),
    path('teacher/dashboard/', teacher_dashboard, name='teacher-dashboard'),
    path('student/dashboard/', student_dashboard, name='student-dashboard'),
]
