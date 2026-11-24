from django.db import models

# Create your models here.
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


@login_required(login_url='usuarios:login')
def dashboard(request):

    # Solo administradores pueden acceder
    if not request.user.is_staff:
        raise PermissionDenied

    return render(request, 'reportes/dashboard.html')