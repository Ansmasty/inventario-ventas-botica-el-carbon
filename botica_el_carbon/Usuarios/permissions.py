from rest_framework import permissions
from rest_framework import serializers
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.translation import gettext_lazy as _
from .models import Usuario

class IsAdministrator(permissions.BasePermission):
    """
    Permite acceso solo a usuarios con rol de administrador.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.rol == 'admin'

class IsManager(permissions.BasePermission):
    """
    Permite acceso solo a usuarios con rol de manager.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.rol == 'manager'

class IsStaff(permissions.BasePermission):
    """
    Permite acceso solo a usuarios con rol de staff.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.rol == 'staff'

class IsAdminOrManager(permissions.BasePermission):
    """
    Permite acceso a administradores y managers.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.rol in ['admin', 'manager']

class IsAdminOrManagerOrStaff(permissions.BasePermission):
    """
    Permite acceso a administradores, managers y staff.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.rol in ['admin', 'manager', 'staff']

class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Permite acceso al propietario del objeto o administradores.
    """
    def has_object_permission(self, request, view, obj):
        # El administrador siempre tiene acceso
        if request.user.rol == 'admin':
            return True
        
        # Verifica si el objeto tiene un campo user que coincida con el usuario actual
        if hasattr(obj, 'user'):
            return obj.user == request.user
        elif hasattr(obj, 'usuario'):
            return obj.usuario == request.user
        elif hasattr(obj, 'created_by'):
            return obj.created_by == request.user
        
        return False

class ReadOnly(permissions.BasePermission):
    """
    Permite acceso de solo lectura a cualquier usuario autenticado
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.method in permissions.SAFE_METHODS

# Permisos basados en DjangoModelPermissions (utilizan los permisos del sistema)
class HasModelPermission(permissions.DjangoModelPermissions):
    """
    Permisos basados en los permisos del modelo Django.
    Extiende los permisos estándar para incluir permisos de visualización.
    """
    perms_map = {
        'GET': ['%(app_label)s.view_%(model_name)s'],
        'OPTIONS': [],
        'HEAD': [],
        'POST': ['%(app_label)s.add_%(model_name)s'],
        'PUT': ['%(app_label)s.change_%(model_name)s'],
        'PATCH': ['%(app_label)s.change_%(model_name)s'],
        'DELETE': ['%(app_label)s.delete_%(model_name)s'],
    }

class UsuarioCreateSerializer(serializers.ModelSerializer):
    password_confirmation = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = Usuario
        fields = [
            'id', 'username', 'email', 'password', 'password_confirmation', 
            'first_name', 'last_name', 'rol', 'phone_number', 'department', 
            'profile_image'
        ]
        extra_kwargs = {
            'password': {'write_only': True, 'required': True},
            'email': {'required': True},
            'phone_number': {'required': False},
            'department': {'required': False},
            'profile_image': {'required': False}
        }
    
    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password_confirmation'):
            raise serializers.ValidationError({"password": "Las contraseñas no coinciden"})
        
        try:
            validate_password(attrs['password'])
        except DjangoValidationError as e:
            raise serializers.ValidationError({"password": list(e.messages)})
            
        # Validar que el rol sea válido
        if attrs.get('rol') not in [choice[0] for choice in Usuario.ROL_CHOICES]:
            raise serializers.ValidationError({"rol": f"Rol no válido. Opciones: {[choice[0] for choice in Usuario.ROL_CHOICES]}"})
            
        return attrs
    
    def create(self, validated_data):
        user = Usuario.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            rol=validated_data.get('rol', 'user'),
            phone_number=validated_data.get('phone_number', ''),
            department=validated_data.get('department', ''),
            profile_image=validated_data.get('profile_image', None)
        )
        return user