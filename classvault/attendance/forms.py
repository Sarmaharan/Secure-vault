from django import forms
from users.models import User
from .models import Attendance


class AttendanceForm(forms.ModelForm):
    student = forms.ModelChoiceField(
        queryset=User.objects.filter(role=User.Roles.STUDENT),
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = Attendance
        fields = ['student', 'subject', 'date', 'status']
        widgets = {
            'subject': forms.Select(attrs={'class': 'form-select'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }
