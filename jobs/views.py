from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from .models import Profile, Job, Application, Message
from .forms import RegisterForm, JobForm
from django.db import models

def home(request):
    jobs = Job.objects.filter(is_active=True).order_by('-created_at')[:20]
    return render(request, 'jobs/home.html', {'jobs': jobs})

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            role = form.cleaned_data['role']
            profile = Profile.objects.get(user=user)
            profile.role = role
            profile.save()
            return redirect('jobs:login')
    else:
        form = RegisterForm()
    return render(request, 'jobs/register.html', {'form': form})

def login_view(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('jobs:home')
        else:
            error = 'Invalid credentials'
    return render(request, 'jobs/login.html', {'error': error})

def logout_view(request):
    logout(request)
    return redirect('jobs:home')

def job_list(request):
    q = request.GET.get('q', '')
    jobs = Job.objects.filter(is_active=True)
    if q:
        jobs = jobs.filter(models.Q(title__icontains=q) | models.Q(company__icontains=q) | models.Q(location__icontains=q))
    return render(request, 'jobs/home.html', {'jobs': jobs, 'q': q})

def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    return render(request, 'jobs/job_detail.html', {'job': job})

@login_required
def post_job(request):
    if request.user.profile.role != 'recruiter':
        return redirect('jobs:home')
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = request.user
            job.save()
            return redirect('jobs:job_detail', job_id=job.id)
    else:
        form = JobForm()
    return render(request, 'jobs/post_job.html', {'form': form})

@login_required
def apply_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.user.profile.role != 'candidate':
        return redirect('jobs:job_detail', job_id=job.id)
    if request.method == 'POST':
        resume_text = request.POST.get('resume_text', '')
        Application.objects.create(job=job, candidate=request.user, resume_text=resume_text)
        return redirect('jobs:job_detail', job_id=job.id)
    return render(request, 'jobs/job_detail.html', {'job': job})

@login_required
def candidate_list(request):
    if request.user.profile.role != 'recruiter':
        return redirect('jobs:home')
    jobs = Job.objects.filter(recruiter=request.user)
    applications = Application.objects.filter(job__in=jobs).select_related('candidate', 'job')
    candidate_map = {}
    for a in applications:
        candidate_map[a.candidate.id] = a.candidate
    candidates = candidate_map.values()
    return render(request, 'jobs/candidate_list.html', {'candidates': candidates, 'applications': applications})

@login_required
def chat_window(request, user_id):
    other = get_object_or_404(User, id=user_id)
    return render(request, 'jobs/chat_window.html', {'other': other})

@login_required
def ajax_send_message(request):
    if request.method == 'POST':
        sender = request.user
        receiver_id = request.POST.get('receiver')
        text = request.POST.get('text')
        job_id = request.POST.get('job') or None
        receiver = get_object_or_404(User, id=receiver_id)
        job = None
        if job_id:
            job = Job.objects.filter(id=job_id).first()
        msg = Message.objects.create(sender=sender, receiver=receiver, text=text, job=job)
        return JsonResponse({'status': 'ok', 'id': msg.id, 'timestamp': msg.timestamp.strftime('%Y-%m-%d %H:%M:%S')})
    return JsonResponse({'status': 'fail'})

@login_required
def ajax_get_messages(request):
    other_id = request.GET.get('other')
    other = get_object_or_404(User, id=other_id)
    msgs = Message.objects.filter(models.Q(sender=request.user, receiver=other) | models.Q(sender=other, receiver=request.user)).order_by('timestamp')
    data = [{'sender': m.sender.username, 'receiver': m.receiver.username, 'text': m.text, 'timestamp': m.timestamp.strftime('%Y-%m-%d %H:%M:%S')} for m in msgs]
    return JsonResponse({'messages': data})
