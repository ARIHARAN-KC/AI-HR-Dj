# views.py
from django.shortcuts import redirect, render
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from core.forms import AccessibilityFeedbackForm, CustomUserCreationForm

def home_view(request):
    return render(request, 'core/index.html')

def faq_view(request):
    return render(request, 'core/faq.html')

def accessibility_view(request):
    if request.method == 'POST':
        form = AccessibilityFeedbackForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thank you for your feedback!')
            return redirect('core:accessibility')
    else:
        form = AccessibilityFeedbackForm()
    
    return render(request, 'core/accessibility.html', {'form': form})

def register_view(request):
    if request.user.is_authenticated:
        return redirect('candidate:dashboard')  # Changed from 'core:home'
        
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            # Redirect based on user type
            if user.is_staff:
                return redirect('hr_dashboard')  # Replace with your HR dashboard URL
            return redirect('candidate:dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'core/register.html', {'form': form})

def signin_view(request):
    if request.user.is_authenticated:
        # If user is already logged in, redirect based on their type
        if request.user.is_staff:
            return redirect('hr_dashboard')  # Replace with your HR dashboard URL
        return redirect('candidate:dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                # Redirect based on user type
                if user.is_staff:
                    return redirect('hr_dashboard')  # Replace with your HR dashboard URL
                return redirect('candidate:dashboard')
        messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    
    return render(request, 'core/login.html', {'form': form})

@login_required
def signout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('core:home')