from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from .models import Usuario

def create_default_groups():
    """
    Crea los grupos predeterminados con permisos básicos.
    """
    # 1. Grupo de Administradores
    admin_group, _ = Group.objects.get_or_create(name='Administrators')
    
    # 2. Grupo de Managers
    manager_group, _ = Group.objects.get_or_create(name='Managers')
    
    # 3. Grupo de Staff
    staff_group, _ = Group.objects.get_or_create(name='Staff')
    
    # 4. Grupo de Usuarios
    users_group, _ = Group.objects.get_or_create(name='Users')
    
    # Permisos para Usuarios
    try:
        user_ct = ContentType.objects.get_for_model(Usuario)
        
        # Permisos de Administrador (ver y modificar usuarios)
        admin_permissions = [
            Permission.objects.get(content_type=user_ct, codename='add_usuario'),
            Permission.objects.get(content_type=user_ct, codename='change_usuario'),
            Permission.objects.get(content_type=user_ct, codename='delete_usuario'),
            Permission.objects.get(content_type=user_ct, codename='view_usuario')
        ]
        admin_group.permissions.add(*admin_permissions)
        
        # Permisos de Manager (ver usuarios)
        manager_group.permissions.add(
            Permission.objects.get(content_type=user_ct, codename='view_usuario')
        )
    except (ContentType.DoesNotExist, Permission.DoesNotExist) as e:
        print(f"Error al asignar permisos básicos: {e}")