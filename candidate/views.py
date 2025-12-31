
import json
import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.contrib import messages
from django.utils import timezone
from django.db.models import Avg, Count
from datetime import timedelta
from .models import Interview, InterviewResult, Recommendation, Resume
from .forms import InterviewForm, ResumeUploadForm
from .llm_integration import extract_text_from_file, generate_questions_from_resume, evaluate_answer
import logging

logger = logging.getLogger(__name__)

# Utility function to reduce repetitive get_object_or_404 calls
def get_user_object_or_404(model, user, **kwargs):
    return get_object_or_404(model, user=user, **kwargs)

@login_required
def upload_resume(request):
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            Resume.objects.filter(user=request.user).update(is_active=False)
            resume = form.save(commit=False)
            resume.user = request.user
            try:
                resume.save()
                text = extract_text_from_file(resume.file.path)
                if text:
                    resume.processed_text = text
                    resume.save()
                    return JsonResponse({'status': 'success'})
                else:
                    resume.delete()
                    logger.error(f"Failed to extract text from resume: {resume.file.path}")
                    return JsonResponse({'error': 'Failed to extract text from resume. Please ensure the file is a valid PDF, DOC, or DOCX.'}, status=400)
            except Exception as e:
                resume.delete()
                logger.error(f"Error processing resume: {str(e)}")
                return JsonResponse({'error': f'Error processing resume: {str(e)}'}, status=500)
        else:
            return JsonResponse({'error': 'Invalid form data'}, status=400)
    else:
        form = ResumeUploadForm()
    return render(request, 'candidate/upload_resume.html', {'form': form})

@login_required
def dashboard(request):
    interviews = Interview.objects.filter(user=request.user).order_by('-created_at')[:3]
    stats = {
        'total_interviews': Interview.objects.filter(user=request.user).count(),
        'average_score': InterviewResult.objects.filter(
            interview__user=request.user
        ).aggregate(avg_score=Avg('overall_score'))['avg_score'] or 0,
        'weakest_area': calculate_weakest_area(request.user),
        'improvement': calculate_improvement(request.user),
    }
    recommendations = Recommendation.objects.filter(
        user=request.user, is_completed=False
    ).order_by('-created_at')[:3]
    
    context = {
        'stats': stats,
        'recent_interviews': get_recent_interviews_with_results(interviews),
        'recommendations': recommendations,
    }
    return render(request, 'candidate/dashboard.html', context)

def calculate_weakest_area(user):
    scores = InterviewResult.objects.filter(interview__user=user).aggregate(
        clarity=Avg('clarity_score'),
        content=Avg('content_score'),
        confidence=Avg('confidence_score'),
    )
    if not any(scores.values()):
        return "Not enough data"
    return min(scores, key=lambda k: scores[k] or float('inf')).capitalize()

def calculate_improvement(user):
    last_month = timezone.now() - timedelta(days=30)
    current_avg = InterviewResult.objects.filter(
        interview__user=user, created_at__gte=last_month
    ).aggregate(avg=Avg('overall_score'))['avg'] or 0
    previous_avg = InterviewResult.objects.filter(
        interview__user=user,
        created_at__lt=last_month,
        created_at__gte=last_month - timedelta(days=30)
    ).aggregate(avg=Avg('overall_score'))['avg'] or 0
    return round(((current_avg - previous_avg) / previous_avg) * 100) if previous_avg else 0

def get_recent_interviews_with_results(interviews):
    recent_interviews = []
    for interview in interviews:
        try:
            result = interview.result
            recent_interviews.append({
                'date': interview.created_at.strftime('%b %d, %Y'),
                'type': interview.get_interview_type_display(),
                'industry': interview.get_industry_display(),
                'score': result.overall_score,
                'feedback': result.feedback_summary,
                'id': interview.id
            })
        except InterviewResult.DoesNotExist:
            continue
    return recent_interviews

@login_required
def interview_mode(request):
    if request.method == 'POST':
        form = InterviewForm(request.POST, user=request.user)
        if form.is_valid():
            interview = form.save(commit=False)
            interview.user = request.user
            interview.save()
            return redirect('candidate:start_interview', interview_id=interview.id)
    else:
        initial = {'mode': request.GET.get('mode')} if request.GET.get('mode') in dict(Interview.INTERVIEW_MODES) else {}
        form = InterviewForm(initial=initial, user=request.user)
    
    template = 'candidate/interview_setup.html' if request.GET.get('mode') in dict(Interview.INTERVIEW_MODES) else 'candidate/interview_mode.html'
    return render(request, template, {'form': form})

@login_required
def start_interview(request, interview_id):
    interview = get_user_object_or_404(Interview, request.user, id=interview_id)
    return render(request, 'candidate/interview_interface.html', {
        'interview': interview,
        'initial_question': interview.questions[0] if interview.questions else None
    })

@login_required
def generate_questions(request, interview_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        interview = get_user_object_or_404(Interview, request.user, id=interview_id)
        resume = Resume.objects.filter(user=request.user, is_active=True).first()
        if not resume or not resume.processed_text:
            return JsonResponse({'error': 'No active resume found'}, status=400)
        
        questions = generate_questions_from_resume(
            resume.processed_text,
            interview.interview_type,
            interview.difficulty,
            interview.job_title
        )
        
        if questions:
            interview.questions = questions
            interview.resume = resume
            interview.save()
            return JsonResponse({'status': 'success', 'questions': questions})
        else:
            return JsonResponse({'error': 'Failed to generate questions'}, status=400)
            
    except Exception as e:
        logger.error(f"Error generating questions: {str(e)}")
        # Return some default questions if generation fails
        default_questions = [
            "Tell me about yourself",
            "Why are you interested in this position?",
            "What are your strengths?",
            "What are your weaknesses?",
            "Where do you see yourself in 5 years?"
        ]
        interview.questions = default_questions
        interview.save()
        return JsonResponse({'status': 'success', 'questions': default_questions})

@login_required
@csrf_exempt
def evaluate_interview_answer(request, interview_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        interview = get_user_object_or_404(Interview, request.user, id=interview_id)
        data = json.loads(request.body)
        required_fields = ['question', 'answer']
        if not all(field in data for field in required_fields):
            return JsonResponse({'error': 'Missing required fields'}, status=400)
        
        evaluation = evaluate_answer(
            question=data['question'],
            answer=data['answer'],
            resume_text=interview.resume.processed_text if interview.resume else None
        )
        return JsonResponse(evaluation if evaluation else {'error': 'Evaluation failed'}, status=200 if evaluation else 400)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.error(f"Error evaluating answer: {str(e)}")
        return JsonResponse({'error': f'Evaluation error: {str(e)}'}, status=500)

@login_required
def save_interview_results(request, interview_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        interview = get_user_object_or_404(Interview, request.user, id=interview_id)
        data = json.loads(request.body)
        results = data.get('results', [])
        if not results:
            return JsonResponse({'error': 'No results provided'}, status=400)
        
        total_score = sum(r['score'] for r in results) / len(results)
        content_score = sum(1 for r in results if r.get('technical_accuracy')) / len(results) * 100
        clarity_score = sum(r.get('communication_quality', 3) for r in results) / len(results) * 20
        
        result = InterviewResult(
            interview=interview,
            overall_score=total_score,
            clarity_score=clarity_score,
            content_score=content_score,
            confidence_score=data.get('confidence_score', 75),
            body_language_score=data.get('body_language_score'),
            feedback_summary="\n".join(r['feedback'] for r in results),
            detailed_feedback={'evaluations': results},
            question_answers=[{
                'question': r['question'],
                'answer': r['answer'],
                'evaluation': r
            } for r in results]
        )
        result.save()
        generate_recommendations(request.user, result)
        interview.completed = True
        interview.save()
        
        return JsonResponse({'status': 'success', 'result_id': result.id})
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        logger.error(f"Error saving results: {str(e)}")
        return JsonResponse({'error': f'Save error: {str(e)}'}, status=500)

def generate_recommendations(user, result):
    recommendations = []
    thresholds = {
        'clarity_score': ('Improve Speaking Clarity', 'Practice pronunciation and pacing exercises.', '#clarity-exercises', 'fas fa-microphone', 'bg-green-100 text-green-600'),
        'content_score': ('Review Technical Concepts', 'Brush up on core technical concepts.', '#technical-review', 'fas fa-book', 'bg-blue-100 text-blue-600'),
        'confidence_score': ('Practice Confidence Building', 'Try our confidence-building exercises.', '#confidence-building', 'fas fa-brain', 'bg-purple-100 text-purple-600'),
        'body_language_score': ('Improve Body Language', 'Practice maintaining eye contact and posture.', '#body-language', 'fas fa-user', 'bg-yellow-100 text-yellow-600'),
    }
    
    for score_field, (title, desc, url, icon, color) in thresholds.items():
        score = getattr(result, score_field)
        if score and score < 70:
            recommendations.append(Recommendation(
                user=user, title=title, description=desc, action_url=url,
                icon_class=icon, color_class=color
            ))
    
    if recommendations:
        Recommendation.objects.bulk_create(recommendations)

@login_required
def interview_results(request, interview_id):
    interview = get_user_object_or_404(Interview, request.user, id=interview_id)
    result = get_object_or_404(InterviewResult, interview=interview)
    recommendations = Recommendation.objects.filter(user=request.user, is_completed=False)
    
    return render(request, 'candidate/results.html', {
        'interview': interview,
        'result': result,
        'recommendations': recommendations,
    })

@login_required
def complete_recommendation(request, recommendation_id):
    recommendation = get_user_object_or_404(Recommendation, request.user, id=recommendation_id)
    recommendation.is_completed = True
    recommendation.save()
    return redirect('candidate:dashboard')

@login_required
def recommendations_list(request):
    recommendations = Recommendation.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'candidate/recommendations.html', {'recommendations': recommendations})

@login_required
def interview_history(request):
    interviews = Interview.objects.filter(user=request.user).order_by('-created_at')
    interview_history = [
        {
            'date': interview.created_at.strftime('%b %d, %Y'),
            'type': interview.get_interview_type_display(),
            'mode': interview.get_mode_display(),
            'industry': interview.get_industry_display(),
            'difficulty': interview.get_difficulty_display(),
            'score': interview.result.overall_score,
            'feedback': interview.result.feedback_summary,
            'id': interview.id
        }
        for interview in interviews
        if hasattr(interview, 'result')
    ]
    return render(request, 'candidate/interview_history.html', {'interview_history': interview_history})