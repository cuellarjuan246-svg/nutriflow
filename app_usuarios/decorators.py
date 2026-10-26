from functools import wraps

from django.contrib import messages
from django.shortcuts import redirect


def rol_requerido(*roles):
    """Permite el acceso solo a usuarios autenticados con alguno de los roles dados."""
    def decorador(vista):
        @wraps(vista)
        def envoltorio(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('app_usuarios:login')
            if request.user.rol not in roles:
                messages.error(request, 'No tienes permisos para acceder a esa sección.')
                return redirect('app_usuarios:login')
            return vista(request, *args, **kwargs)
        return envoltorio
    return decorador
