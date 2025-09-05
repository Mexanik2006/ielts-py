from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Attempt, Review
from exams.models import Exam, Group
from groups.models import GroupStudent


@login_required
def submit_attempt(request, exam_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=405)

    exam = get_object_or_404(Exam, id=exam_id)

    if request.user.profile.role != 'student':
        return JsonResponse({'error': 'Only students can submit attempts'}, status=403)

    # Talabaning guruhi
    try:
        student_group = GroupStudent.objects.get(student=request.user).group
    except GroupStudent.DoesNotExist:
        student_group = None

    # Attempt yaratish yoki olish
    attempt, created = Attempt.objects.get_or_create(
        exam=exam,
        student=request.user,
        defaults={
            'group': student_group,
            'status': 'submitted',
            'submitted_at': timezone.now(),
        }
    )

    if not created and attempt.status != 'in_progress':
        return JsonResponse({'error': 'Attempt already submitted'}, status=400)

    # Text javoblar
    answers = {}
    for key, value in request.POST.items():
        if key.startswith('part_') and not key.endswith('_audio'):
            answers[key] = value
    attempt.answers = json.dumps(answers)

    # Audio fayllar
    for key in request.FILES:
        if key.startswith('part_') and key.endswith('_audio'):
            # Faol audio faylni Attempt modelidagi audio maydoniga saqlash
            attempt.audio = request.FILES[key]

    # Status va vaqt
    attempt.status = 'submitted'
    attempt.submitted_at = timezone.now()

    # Agar Reading/Listening bo'lsa, avtomatik baholash
    if exam.section_type in ['reading', 'listening']:
        score = calculate_auto_score(exam, answers)
        if exam.section_type == 'reading':
            attempt.reading_score = score
        else:
            attempt.listening_score = score
        attempt.total_score = score
        attempt.status = 'completed'
        attempt.completed_at = timezone.now()

    attempt.save()

    return JsonResponse({
        'success': True,
        'message': 'Javoblar muvaffaqiyatli yuborildi!',
        'redirect_url': f'/exams/{exam_id}/'
    })


def calculate_auto_score(exam, answers):
    """Calculate score for Reading/Listening exams"""
    correct_count = 0
    total_questions = 0
    
    if exam.section_type == 'reading':
        for passage in exam.reading_passages.all():
            for question in passage.questions.all():
                total_questions += 1
                answer_key = f"q_{question.id}"
                if answer_key in answers and answers[answer_key] == question.correct_answer:
                    correct_count += 1
    
    elif exam.section_type == 'listening':
        for audio in exam.listening_audios.all():
            for question in audio.questions.all():
                total_questions += 1
                answer_key = f"q_{question.id}"
                if answer_key in answers and answers[answer_key] == question.correct_answer:
                    correct_count += 1
    
    if total_questions == 0:
        return 0
    
    # Convert to IELTS band score (simplified)
    percentage = (correct_count / total_questions) * 100
    if percentage >= 90:
        return 9.0
    elif percentage >= 80:
        return 8.0
    elif percentage >= 70:
        return 7.0
    elif percentage >= 60:
        return 6.0
    elif percentage >= 50:
        return 5.0
    elif percentage >= 40:
        return 4.0
    elif percentage >= 30:
        return 3.0
    elif percentage >= 20:
        return 2.0
    else:
        return 1.0

@login_required
def review_attempt(request, attempt_id):
    attempt = get_object_or_404(Attempt, id=attempt_id)
    
    # Only mentors can review
    if request.user.profile.role != 'mentor':
        messages.error(request, "Faqat mentorlar baholashi mumkin.")
        return redirect('dashboard')
    
    # Check if mentor can review this attempt (same group)
    if attempt.group and attempt.group.mentor != request.user:
        messages.error(request, "Siz faqat o'z guruhingiz talabalarini baholashingiz mumkin.")
        return redirect('pending_reviews')
    
    if request.method == 'POST':
        # Create or update review
        review, created = Review.objects.get_or_create(
            attempt=attempt,
            defaults={
                'mentor': request.user,
                'overall_score': 0.0,  # boshlang'ich qiymat
                'task_achievement': 0.0,
                'coherence_cohesion': 0.0,
                'lexical_resource': 0.0,
                'grammatical_range': 0.0,
                'feedback': ''
            }
        )
        
        # Get scores from form
        task_achievement = float(request.POST.get('task_achievement', 0))
        coherence_cohesion = float(request.POST.get('coherence_cohesion', 0))
        lexical_resource = float(request.POST.get('lexical_resource', 0))
        grammatical_range = float(request.POST.get('grammatical_range', 0))
        feedback = request.POST.get('feedback', '')
        
        # Calculate overall score (average)
        overall_score = (task_achievement + coherence_cohesion + lexical_resource + grammatical_range) / 4
        
        # Update review
        review.task_achievement = task_achievement
        review.coherence_cohesion = coherence_cohesion
        review.lexical_resource = lexical_resource
        review.grammatical_range = grammatical_range
        review.overall_score = overall_score
        review.feedback = feedback
        review.save()
        
        # Update attempt
        if attempt.exam.section_type == 'writing':
            attempt.writing_score = overall_score
        elif attempt.exam.section_type == 'speaking':
            attempt.speaking_score = overall_score
        
        attempt.total_score = overall_score
        attempt.status = 'completed'
        attempt.completed_at = timezone.now()
        attempt.save()
        
        messages.success(request, "Baholash muvaffaqiyatli saqlandi!")
        return redirect('pending_reviews')
    
    context = {
        'attempt': attempt,
        'answers': json.loads(attempt.answers) if attempt.answers else {},
    }
    
    return render(request, 'attempts/review_attempt.html', context)

@login_required
def my_attempts(request):
    if request.user.profile.role != 'student':
        return redirect('dashboard')
    
    attempts = Attempt.objects.filter(student=request.user).order_by('-created_at')
    
    context = {
        'attempts': attempts,
    }
    
    return render(request, 'attempts/my_attempts.html', context)


@login_required
def pending_reviews(request):
    if request.user.profile.role != 'mentor':
        return redirect('dashboard')

    # Mentor tomonidan boshqariladigan guruhlar
    mentor_groups = Group.objects.filter(mentor=request.user)

    # Shu guruhdagi submitted attempts
    pending_attempts = Attempt.objects.filter(
        group__in=mentor_groups,
        status='submitted',
        exam__section_type__in=['writing', 'speaking']
    ).order_by('-submitted_at')

    # Writing va Speaking count
    writing_count = pending_attempts.filter(exam__section_type='writing').count()
    speaking_count = pending_attempts.filter(exam__section_type='speaking').count()

    context = {
        'pending_attempts': pending_attempts,
        'writing_count': writing_count,
        'speaking_count': speaking_count,
    }

    return render(request, 'attempts/pending_reviews.html', context)
