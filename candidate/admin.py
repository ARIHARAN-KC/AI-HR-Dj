from django.contrib import admin
from .models import Interview, InterviewResult, Recommendation

@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'interview_type', 'industry', 'get_score')
    list_filter = ('interview_type', 'industry', 'completed')
    search_fields = ('user__email', 'job_title')

    def get_score(self, obj):
        return obj.result.overall_score if hasattr(obj, 'result') else 'N/A'
    get_score.short_description = 'Score'
    get_score.admin_order_field = 'result__overall_score'

admin.site.register(InterviewResult)
admin.site.register(Recommendation)
