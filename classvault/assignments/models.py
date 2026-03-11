from django.conf import settings
from django.db import models
from django.utils import timezone
from subjects.models import Subject


class Assignment(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='assignments')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    file = models.FileField(upload_to='assignments/files/', blank=True, null=True)
    deadline = models.DateTimeField()
    max_marks = models.PositiveIntegerField(default=100)
    late_penalty = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Submission(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    file = models.FileField(upload_to='assignments/submissions/')
    submitted_at = models.DateTimeField(auto_now_add=True)
    marks = models.FloatField(blank=True, null=True)
    final_marks = models.FloatField(blank=True, null=True)
    feedback = models.TextField(blank=True)

    class Meta:
        unique_together = ('assignment', 'student')

    @property
    def is_late(self):
        return self.submitted_at > self.assignment.deadline

    def apply_penalty(self):
        if self.marks is None:
            return None
        if self.is_late:
            return round(self.marks - (self.marks * self.assignment.late_penalty / 100), 2)
        return self.marks

    def save(self, *args, **kwargs):
        self.final_marks = self.apply_penalty() if self.marks is not None else self.final_marks
        super().save(*args, **kwargs)


class Marks(models.Model):
    submission = models.OneToOneField(Submission, on_delete=models.CASCADE, related_name='mark_record')
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    marks_obtained = models.FloatField()
    remarks = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.submission.student} - {self.submission.assignment}'
