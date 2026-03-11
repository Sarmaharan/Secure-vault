from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render
from assignments.models import Assignment, Submission
from attendance.models import Attendance
from notes.models import Note
from subjects.models import Subject
from .decorators import role_required
from .forms import LoginForm, UserRegisterForm, UserUpdateForm
from .models import User


def home_view(request):
    return render(request, 'home.html')


def register_view(request):
    form = UserRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        if not user.role:
            user.role = User.Roles.STUDENT
        user.save()
        messages.success(request, 'Registration successful. Please login.')
        return redirect('login')
    return render(request, 'users/register.html', {'form': form})


class CustomLoginView(LoginView):
    template_name = 'users/login.html'
    authentication_form = LoginForm


@login_required
def logout_view(request):
    logout(request)
    return redirect('home')


@login_required
def dashboard_redirect(request):
    if request.user.role == User.Roles.ADMIN:
        return redirect('admin-dashboard')
    if request.user.role == User.Roles.TEACHER:
        return redirect('teacher-dashboard')
    return redirect('student-dashboard')


@login_required
@role_required(User.Roles.ADMIN)
def admin_dashboard(request):
    context = {
        'total_teachers': User.objects.filter(role=User.Roles.TEACHER).count(),
        'total_students': User.objects.filter(role=User.Roles.STUDENT).count(),
        'total_subjects': Subject.objects.count(),
        'total_assignments': Assignment.objects.count(),
        'notes': Note.objects.select_related('subject', 'uploaded_by').order_by('-upload_date')[:8],
    }
    return render(request, 'users/admin_dashboard.html', context)


@login_required
@role_required(User.Roles.ADMIN)
def manage_users(request):
    users = User.objects.all().order_by('role', 'username')
    return render(request, 'users/manage_users.html', {'users': users})


@login_required
@role_required(User.Roles.ADMIN)
def create_user(request):
    form = UserRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'User created successfully.')
        return redirect('manage-users')
    return render(request, 'users/user_form.html', {'form': form, 'title': 'Create User'})


@login_required
@role_required(User.Roles.ADMIN)
def edit_user(request, pk):
    user_obj = get_object_or_404(User, pk=pk)
    form = UserUpdateForm(request.POST or None, instance=user_obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'User updated successfully.')
        return redirect('manage-users')
    return render(request, 'users/user_form.html', {'form': form, 'title': 'Update User'})


@login_required
@role_required(User.Roles.ADMIN)
def delete_user(request, pk):
    user_obj = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user_obj.delete()
        messages.success(request, 'User deleted.')
        return redirect('manage-users')
    return render(request, 'confirm_delete.html', {'object': user_obj, 'cancel_url': 'manage-users'})


@login_required
@role_required(User.Roles.TEACHER)
def teacher_dashboard(request):
    teacher = request.user
    context = {
        'total_notes': Note.objects.filter(uploaded_by=teacher).count(),
        'total_assignments': Assignment.objects.filter(created_by=teacher).count(),
        'attendance_records': Attendance.objects.filter(marked_by=teacher).count(),
    }
    return render(request, 'users/teacher_dashboard.html', context)


@login_required
@role_required(User.Roles.STUDENT)
def student_dashboard(request):
    student = request.user
    attendance_records = Attendance.objects.filter(student=student)
    present_count = attendance_records.filter(status=Attendance.Status.PRESENT).count()
    total_count = attendance_records.count()
    attendance_pct = (present_count / total_count * 100) if total_count else 0
    context = {
        'subjects_enrolled': Subject.objects.count(),
        'pending_assignments': Assignment.objects.exclude(submissions__student=student).count(),
        'marks_received': Submission.objects.filter(student=student, marks__isnull=False).count(),
        'attendance_percentage': round(attendance_pct, 2),
    }
    return render(request, 'users/student_dashboard.html', context)
