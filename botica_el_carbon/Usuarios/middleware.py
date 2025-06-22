import re
from django.http import JsonResponse
from django.urls import resolve
from django.utils.deprecation import MiddlewareMixin

class RoleMiddleware(MiddlewareMixin):
    """
    Middleware para controlar acceso basado en roles a ciertas URL patterns
    """
    # Configuración de patrones de URL y roles permitidos
    URL_ROLE_PATTERNS = {
        # Patrones que solo los administradores pueden acceder
        r'^/admin/': ['admin'],
        r'^/api/usuarios/': ['admin', 'manager'],
        r'^/inventario/admin/': ['admin', 'manager'],
        
        # Patrones que administradores, managers y staff pueden acceder
        r'^/inventario/': ['admin', 'manager', 'staff'],
        r'^/ventas/': ['admin', 'manager', 'staff'],
        
        # Patrones para usuarios regulares
        r'^/catalogo/': ['admin', 'manager', 'staff', 'user'],
    }
    
    def process_request(self, request):
        # Skip para rutas de autenticación y public
        public_paths = ['/api/login/', '/api/token/refresh/', '/static/']
        for path in public_paths:
            if request.path.startswith(path):
                return None
        
        # Verificar si el usuario está autenticado
        if not request.user.is_authenticated:
            # Si es una solicitud API, devolver error JSON
            if request.path.startswith('/api/'):
                return JsonResponse({'error': 'Autenticación requerida'}, status=401)
            return None  # Dejar que Django maneje la redirección de autenticación normal
        
        # Verificar acceso basado en patrones de URL
        user_rol = request.user.rol
        
        for pattern, allowed_roles in self.URL_ROLE_PATTERNS.items():
            if re.match(pattern, request.path) and user_rol not in allowed_roles:
                if request.path.startswith('/api/'):
                    return JsonResponse({'error': 'Acceso denegado'}, status=403)
                else:
                    # Para vistas normales, redirigir a una página de acceso denegado
                    # o manejar según tus necesidades
                    return None
        
        return None