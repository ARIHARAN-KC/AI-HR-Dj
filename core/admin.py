from django.contrib import admin
from .models import AccessibilityFeedback
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin

@admin.register(AccessibilityFeedback)
class AccessibilityFeedbackAdmin(admin.ModelAdmin):
    list_display = ('name', 'email','submitted_at')
    readonly_fields = ('submitted_at',)
    search_fields = ('name','email','feedback')
    list_filter = ('submitted_at',)

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('date_joined',)

# Unregister the default User admin and re-register with custom config
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)