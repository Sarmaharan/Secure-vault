from django.contrib import admin
from .models import Assignment, Marks, Submission

admin.site.register(Assignment)
admin.site.register(Submission)
admin.site.register(Marks)
