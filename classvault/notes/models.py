from django.conf import settings
from django.db import models
from subjects.models import Subject


class Note(models.Model):
    title = models.CharField(max_length=200)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='notes')
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    file = models.FileField(upload_to='notes/')
    upload_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
