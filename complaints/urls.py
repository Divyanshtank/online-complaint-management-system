from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='complaints/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='complaints/password_reset.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='complaints/password_reset_done.html'), name='password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='complaints/password_reset_confirm.html'), name='password_reset_confirm'),
    path('password-reset-complete/', auth_views.PasswordResetCompleteView.as_view(template_name='complaints/password_reset_complete.html'), name='password_reset_complete'),

    path('dashboard/', views.dashboard, name='dashboard'),
    path('complaint/new/', views.create_complaint, name='create_complaint'),
    path('complaint/<str:tracking_id>/', views.complaint_detail, name='complaint_detail'),
    path('complaint/<str:tracking_id>/edit/', views.edit_complaint, name='edit_complaint'),
    path('complaint/<str:tracking_id>/delete/', views.delete_complaint, name='delete_complaint'),

    path('staff/', views.staff_dashboard, name='staff_dashboard'),
    path('staff/resolve/<str:tracking_id>/', views.resolve_complaint, name='resolve_complaint'),

    path('api/track/<str:tracking_id>/', views.api_track_complaint, name='api_track_complaint'),
]