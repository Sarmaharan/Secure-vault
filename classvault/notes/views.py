from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from users.decorators import role_required
from users.models import User
from .forms import NoteForm
from .models import Note


@login_required
def note_list(request):
    notes = Note.objects.select_related('subject', 'uploaded_by').order_by('-upload_date')
    return render(request, 'notes/note_list.html', {'notes': notes})


@login_required
@role_required(User.Roles.TEACHER)
def note_create(request):
    form = NoteForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        note = form.save(commit=False)
        note.uploaded_by = request.user
        note.save()
        messages.success(request, 'Note uploaded.')
        return redirect('note-list')
    return render(request, 'notes/note_form.html', {'form': form, 'title': 'Upload Note'})


@login_required
@role_required(User.Roles.TEACHER)
def note_edit(request, pk):
    note = get_object_or_404(Note, pk=pk, uploaded_by=request.user)
    form = NoteForm(request.POST or None, request.FILES or None, instance=note)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Note updated.')
        return redirect('note-list')
    return render(request, 'notes/note_form.html', {'form': form, 'title': 'Edit Note'})


@login_required
@role_required(User.Roles.TEACHER)
def note_delete(request, pk):
    note = get_object_or_404(Note, pk=pk, uploaded_by=request.user)
    if request.method == 'POST':
        note.delete()
        messages.success(request, 'Note deleted.')
        return redirect('note-list')
    return render(request, 'confirm_delete.html', {'object': note, 'cancel_url': 'note-list'})
