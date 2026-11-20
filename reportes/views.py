from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse


@login_required(login_url='usuarios:login')
def dashboard(request):

    if not request.user.is_staff:
        raise PermissionDenied

    return HttpResponse("Bienvenido al Dashboard de QuickLunch")
