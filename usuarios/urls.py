from django.urls import path
from django.contrib.auth import views as auth_views

app_name = 'usuarios'

urlpatterns = [
    path('', auth_views.LoginView.as_view(template_name='usuarios/login.html'), name='login'),
    path('salir/', auth_views.LogoutView.as_view(next_page='usuarios:login'), name='logout'),
    ]