from django import forms
from django.contrib.auth.models import User
from .models import Job

class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    role = forms.ChoiceField(choices=[('recruiter','Recruiter'),('candidate','Candidate')])

    class Meta:
        model = User
        fields = ['username','email','password']

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['title','company','location','description']
