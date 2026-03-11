from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from users.decorators import role_required
from users.models import User
from .forms import AttendanceForm
from .models import Attendance


@login_required
@role_required(User.Roles.TEACHER)
def mark_attendance(request):
    form = AttendanceForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        attendance = form.save(commit=False)
        attendance.marked_by = request.user
        attendance.save()
        messages.success(request, 'Attendance marked.')
        return redirect('attendance-list')
    return render(request, 'attendance/attendance_form.html', {'form': form})


@login_required
def attendance_list(request):
    if request.user.role == User.Roles.STUDENT:
        records = Attendance.objects.filter(student=request.user).select_related('subject')
    elif request.user.role == User.Roles.TEACHER:
        records = Attendance.objects.filter(marked_by=request.user).select_related('student', 'subject')
    else:
        records = Attendance.objects.select_related('student', 'subject')
    return render(request, 'attendance/attendance_list.html', {'records': records})
