# apps/accounts/permissions.py
from django.core.exceptions import PermissionDenied

def role_required(allowed_roles):
    """
    Decorador para vistas Django que valida el rol del usuario.
    allowed_roles: lista de roles permitidos.
    """
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            user = request.user
            if not user.is_authenticated:
                raise PermissionDenied
            if user.role not in allowed_roles:
                raise PermissionDenied
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator
