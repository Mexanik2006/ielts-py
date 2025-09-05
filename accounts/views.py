from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Avg, Q
from groups.models import Group, GroupStudent
from attempts.models import Attempt
from exams.models import ExamAssignment

def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            # Role-based redirect
            if user.profile.role == 'admin':
                return redirect('/admin/')
            elif user.profile.role == 'mentor':
                return redirect('/mentor/')
            else:  # student
                return redirect('/student/')
        else:
            messages.error(request, "Username yoki parol noto'g'ri!")
    
    return render(request, 'accounts/login.html')

def user_logout(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard(request):
    user = request.user
    
    if user.profile.role == 'admin':
        return redirect('/admin/')
    elif user.profile.role == 'mentor':
        return redirect('mentor_dashboard')
    else:  # student
        return redirect('student_dashboard')

@login_required
def mentor_dashboard(request):
    if request.user.profile.role != 'mentor':
        return redirect('dashboard')
    
    # Get mentor's groups and students
    mentor_groups = Group.objects.filter(mentor=request.user)
    total_students = GroupStudent.objects.filter(group__in=mentor_groups).count()
    
    # Get pending reviews
    pending_reviews = Attempt.objects.filter(
        group__in=mentor_groups,
        status='submitted',
        exam__section_type__in=['writing', 'speaking']
    ).count()
    
    # Get recent attempts
    recent_attempts = Attempt.objects.filter(
        group__in=mentor_groups
    ).order_by('-created_at')[:5]
    
    context = {
        'mentor_groups': mentor_groups,
        'total_students': total_students,
        'pending_reviews': pending_reviews,
        'recent_attempts': recent_attempts,
    }
    
    return render(request, 'accounts/mentor_dashboard.html', context)

@login_required
def student_dashboard(request):
    if request.user.profile.role != 'student':
        return redirect('dashboard')
    
    # Get student's group
    try:
        student_group = GroupStudent.objects.get(student=request.user).group
    except GroupStudent.DoesNotExist:
        student_group = None
    
    # Get available exams for student's group
    if student_group:
        available_exams = ExamAssignment.objects.filter(
            Q(group=student_group) | Q(all_groups=True)
        ).select_related('exam')
    else:
        available_exams = ExamAssignment.objects.filter(all_groups=True).select_related('exam')
    
    all_student_attempts = Attempt.objects.filter(student=request.user)
    
    recent_attempts = all_student_attempts.order_by('-created_at')[:5]
    
    total_attempts = all_student_attempts.count()
    completed_attempts = all_student_attempts.filter(status='completed').count()
    avg_score = all_student_attempts.filter(status='completed').aggregate(
        avg_score=Avg('total_score')
    )['avg_score'] or 0
    
    context = {
        'student_group': student_group,
        'available_exams': available_exams,
        'student_attempts': recent_attempts,
        'total_attempts': total_attempts,
        'completed_attempts': completed_attempts,
        'avg_score': round(avg_score, 1),
    }
    
    return render(request, 'accounts/student_dashboard.html', context)
