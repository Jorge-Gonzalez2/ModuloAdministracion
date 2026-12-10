"""Rutas principales de QuickLunch.

Delega las rutas de inicio de sesión a ``usuarios`` y las del panel
administrativo a ``reportes``.
"""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),

    # Inicio de sesion
    path('', include('usuarios.urls')),

    # Interior de QuickLunch
    path('reportes/', include('reportes.urls')),
]
