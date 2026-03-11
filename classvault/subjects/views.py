from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from users.decorators import role_required
from users.models import User
from .forms import SubjectForm
from .models import Subject


@login_required
@role_required(User.Roles.ADMIN)
def subject_list(request):
    return render(request, 'subjects/subject_list.html', {'subjects': Subject.objects.all()})


@login_required
@role_required(User.Roles.ADMIN)
def subject_create(request):
    form = SubjectForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Subject created.')
        return redirect('subject-list')
    return render(request, 'subjects/subject_form.html', {'form': form, 'title': 'Create Subject'})


@login_required
@role_required(User.Roles.ADMIN)
def subject_edit(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    form = SubjectForm(request.POST or None, instance=subject)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Subject updated.')
        return redirect('subject-list')
    return render(request, 'subjects/subject_form.html', {'form': form, 'title': 'Update Subject'})


@login_required
@role_required(User.Roles.ADMIN)
def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        subject.delete()
        messages.success(request, 'Subject deleted.')
        return redirect('subject-list')
    return render(request, 'confirm_delete.html', {'object': subject, 'cancel_url': 'subject-list'})
