# candidate/models.py
import uuid
import os
from django.db import models
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from core.models import TimeStampedModel

User = get_user_model()

def user_resume_path(instance, filename):
    return f'user_{instance.user.id}/resumes/{uuid.uuid4().hex}_{filename}'

def validate_file_size(value):
    max_size = 5 * 1024 * 1024  # 5MB
    if value.size > max_size:
        raise ValidationError(f'File size cannot exceed {max_size / (1024 * 1024)} MB.')

from django.db import models
from django.contrib.auth.models import User

class Resume(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.FileField(upload_to='resumes/%Y/%m/%d/')
    video = models.FileField(upload_to='videos/%Y/%m/%d/', null=True, blank=True)
    processed_text = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Resume for {self.user.username}"

    def save(self, *args, **kwargs):
        os.makedirs(os.path.dirname(self.file.path), exist_ok=True)
        super().save(*args, **kwargs)

    class Meta:
        indexes = [
            models.Index(fields=['user', 'is_active']),
        ]

class Interview(TimeStampedModel):
    INTERVIEW_TYPES = (
        ('technical', 'Technical'),
        ('behavioral', 'Behavioral'),
        ('case_study', 'Case Study'),
        ('mixed', 'Mixed'),
    )
    INTERVIEW_MODES = (
        ('video', 'Video'),
        ('audio', 'Audio'),
        ('text', 'Text'),
    )
    INDUSTRY_CHOICES = (
        ('software', 'Software Engineering'),
        ('data_science', 'Data Science'),
        ('product', 'Product Management'),
        ('ux_design', 'UX Design'),
        ('marketing', 'Marketing'),
        ('finance', 'Finance'),
        ('consulting', 'Consulting'),
        ('other', 'Other'),
    )
    DIFFICULTY_LEVELS = (
        ('beginner', 'Beginner (Entry Level)'),
        ('intermediate', 'Intermediate (Mid Career)'),
        ('advanced', 'Advanced (Senior Level)'),
        ('expert', 'Expert (Executive Level)'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='interviews')
    interview_type = models.CharField(max_length=20, choices=INTERVIEW_TYPES, default='behavioral')
    mode = models.CharField(max_length=20, choices=INTERVIEW_MODES, default='video')
    industry = models.CharField(max_length=20, choices=INDUSTRY_CHOICES, default='software')
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_LEVELS, default='advanced')
    job_title = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    completed = models.BooleanField(default=False)
    custom_questions = models.BooleanField(default=False)
    resume = models.ForeignKey(Resume, on_delete=models.SET_NULL, null=True, blank=True)
    questions = models.JSONField(default=list)
    audio_files = models.JSONField(default=list)

    def __str__(self):
        return f"{self.get_interview_type_display()} Interview - {self.user.email}"

    class Meta:
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['completed']),
        ]

class InterviewResult(TimeStampedModel):
    interview = models.OneToOneField(Interview, on_delete=models.CASCADE, related_name='result')
    overall_score = models.PositiveIntegerField()
    clarity_score = models.PositiveIntegerField()
    content_score = models.PositiveIntegerField()
    confidence_score = models.PositiveIntegerField()
    body_language_score = models.PositiveIntegerField(null=True, blank=True)
    feedback_summary = models.TextField()
    detailed_feedback = models.JSONField(default=dict)
    question_answers = models.JSONField(default=list)
    
    @property
    def average_score(self):
        scores = [self.clarity_score, self.content_score, self.confidence_score]
        return round(sum(scores) / len(scores))
    
    def __str__(self):
        return f"Results for {self.interview}"

    class Meta:
        indexes = [
            models.Index(fields=['interview']),
        ]

class Recommendation(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recommendations')
    title = models.CharField(max_length=200)
    description = models.TextField()
    action_url = models.CharField(max_length=200)
    icon_class = models.CharField(max_length=50)
    color_class = models.CharField(max_length=50)
    is_completed = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Recommendation for {self.user.email}: {self.title}"

    class Meta:
        indexes = [
            models.Index(fields=['user', 'is_completed', 'created_at']),
        ]