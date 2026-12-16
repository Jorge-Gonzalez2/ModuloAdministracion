"""Rutas de inicio y cierre de sesión.

Se usan las vistas de autenticación incluidas en Django, por lo que esta
app no necesita vistas propias.
"""

from django.contrib.auth import views as auth_views
from django.urls import path

app_name = "usuarios"

urlpatterns = [
    path(
        "",
        auth_views.LoginView.as_view(template_name="usuarios/login.html"),
        name="login",
    ),
    path(
        "salir/",
        auth_views.LogoutView.as_view(next_page="usuarios:login"),
        name="logout",
    ),
]
