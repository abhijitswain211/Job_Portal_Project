from django.contrib import admin
from .models import Profile, Job, Application, Message

admin.site.register(Profile)
admin.site.register(Job)
admin.site.register(Application)
admin.site.register(Message)
