from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('faq/', views.faq_view, name='faq'),
    path('accessibility/', views.accessibility_view, name='accessibility'),
    path('register/', views.register_view, name='register'),
    path('login/', views.signin_view, name='login'),
    path('logout/', views.signout_view, name='logout'),
]