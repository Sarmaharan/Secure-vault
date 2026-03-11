from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from users.decorators import role_required
from users.models import User
from .forms import AssignmentForm, MarkForm, SubmissionForm
from .models import Assignment, Marks, Submission


@login_required
def assignment_list(request):
    assignments = Assignment.objects.select_related('subject', 'created_by').order_by('deadline')
    return render(request, 'assignments/assignment_list.html', {'assignments': assignments})


@login_required
@role_required(User.Roles.TEACHER)
def assignment_create(request):
    form = AssignmentForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        assignment = form.save(commit=False)
        assignment.created_by = request.user
        assignment.save()
        messages.success(request, 'Assignment created.')
        return redirect('assignment-list')
    return render(request, 'assignments/assignment_form.html', {'form': form, 'title': 'Create Assignment'})


@login_required
@role_required(User.Roles.STUDENT)
def submit_assignment(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    submission = Submission.objects.filter(assignment=assignment, student=request.user).first()
    form = SubmissionForm(request.POST or None, request.FILES or None, instance=submission)
    if request.method == 'POST' and form.is_valid():
        sub = form.save(commit=False)
        sub.assignment = assignment
        sub.student = request.user
        sub.save()
        if sub.is_late:
            messages.warning(request, 'Late submission penalty applied.')
        else:
            messages.success(request, 'Assignment submitted.')
        return redirect('assignment-list')
    return render(request, 'assignments/submission_form.html', {'form': form, 'assignment': assignment})


@login_required
@role_required(User.Roles.TEACHER)
def submission_list(request):
    submissions = Submission.objects.select_related('assignment', 'student').filter(assignment__created_by=request.user)
    return render(request, 'assignments/submission_list.html', {'submissions': submissions})


@login_required
@role_required(User.Roles.TEACHER)
def enter_marks(request, submission_id):
    submission = get_object_or_404(Submission, pk=submission_id, assignment__created_by=request.user)
    mark_obj = Marks.objects.filter(submission=submission).first()
    form = MarkForm(request.POST or None, instance=mark_obj)
    if request.method == 'POST' and form.is_valid():
        mark = form.save(commit=False)
        mark.submission = submission
        mark.teacher = request.user
        mark.save()
        submission.marks = mark.marks_obtained
        submission.save()
        messages.success(request, 'Marks saved.')
        return redirect('submission-list')
    return render(request, 'assignments/mark_form.html', {'form': form, 'submission': submission})


@login_required
@role_required(User.Roles.STUDENT)
def my_marks(request):
    submissions = Submission.objects.filter(student=request.user).select_related('assignment', 'assignment__subject')
    return render(request, 'assignments/my_marks.html', {'submissions': submissions})
