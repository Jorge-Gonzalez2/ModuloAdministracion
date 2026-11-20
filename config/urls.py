from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # Inicio de sesion
    path('', include('usuarios.urls')),

    # Interior de QuickLunch
    path('reportes/', include('reportes.urls')),
]