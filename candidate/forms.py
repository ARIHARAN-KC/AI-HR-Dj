from django import forms
from .models import Interview, InterviewResult, Recommendation, Resume

class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ('file', 'video')
        widgets = {
            'file': forms.FileInput(attrs={'accept': '.pdf,.doc,.docx'}),
            'video': forms.FileInput(attrs={'accept': '.mp4,.webm,.ogg'}),
        }

class InterviewForm(forms.ModelForm):
    resume = forms.ModelChoiceField(
        queryset=Resume.objects.none(),
        required=False,
        label="Select Resume",
        widget=forms.Select(attrs={
            'class': 'block w-full pl-4 pr-10 py-3 text-base border-gray-300 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 rounded-lg shadow-sm'
        })
    )

    class Meta:
        model = Interview
        fields = ['mode', 'interview_type', 'industry', 'difficulty', 'job_title', 'resume', 'custom_questions', 'notes']
        widgets = {
            'mode': forms.RadioSelect(),
            'interview_type': forms.RadioSelect(),
            'industry': forms.Select(attrs={
                'class': 'block w-full pl-4 pr-10 py-3 text-base border-gray-300 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 rounded-lg shadow-sm',
            }),
            'difficulty': forms.Select(attrs={
                'class': 'block w-full pl-4 pr-10 py-3 text-base border-gray-300 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 rounded-lg shadow-sm',
            }),
            'job_title': forms.TextInput(attrs={
                'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500',
                'placeholder': 'e.g. Senior Software Engineer'
            }),
            'custom_questions': forms.CheckboxInput(attrs={
                'class': 'focus:ring-primary-500 h-5 w-5 text-primary-600 border-gray-300 rounded'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500',
                'rows': 3,
                'placeholder': 'Any specific topics or companies you want to focus on?'
            }),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['resume'].queryset = Resume.objects.filter(user=user, is_active=True)

class InterviewResultForm(forms.ModelForm):
    class Meta:
        model = InterviewResult
        fields = ['overall_score', 'clarity_score', 'content_score', 'confidence_score', 'body_language_score', 'feedback_summary', 'detailed_feedback']
        widgets = {
            'feedback_summary': forms.Textarea(attrs={'rows': 4}),
            'detailed_feedback': forms.Textarea(attrs={'rows': 6}),
        }

class RecommendationForm(forms.ModelForm):
    class Meta:
        model = Recommendation
        fields = ['title', 'description', 'action_url', 'icon_class', 'color_class']