from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission

class Usuario(AbstractUser):
    # Roles estándar que pueden aplicarse a cualquier aplicación
    ROL_CHOICES = [
        ('admin', 'Administrator'),
        ('manager', 'Manager'),
        ('staff', 'Staff'),
        ('user', 'Regular User'),
    ]

    rol = models.CharField(max_length=20, choices=ROL_CHOICES, default='user')
    is_admin = models.BooleanField(default=False)
    
    # Campos adicionales generales que podrían ser útiles
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    department = models.CharField(max_length=100, blank=True, null=True)
    profile_image = models.ImageField(upload_to='profile_images/', blank=True, null=True)
    last_password_change = models.DateTimeField(blank=True, null=True)

    def save(self, *args, **kwargs):
        # Asignar permisos según el rol
        if self.rol == 'admin':
            self.is_admin = True
            self.is_staff = True 
            self.is_superuser = True
        elif self.rol == 'manager':
            self.is_admin = False
            self.is_staff = True
            self.is_superuser = False
        elif self.rol == 'staff':
            self.is_admin = False
            self.is_staff = True
            self.is_superuser = False
        elif self.rol == 'user':
            self.is_admin = False
            self.is_staff = False
            self.is_superuser = False
        
        # Guardar el usuario
        creating = self._state.adding  # Verificar si es una creación o actualización
        super().save(*args, **kwargs)
        
        # Asignar grupos según el rol (después de guardar para tener ID)
        if creating:
            self.assign_default_groups()

    def assign_default_groups(self):
        """Asignar grupos por defecto según el rol del usuario"""
        # Limpiar grupos actuales
        self.groups.clear()
        
        # Asignar nuevos grupos según el rol
        if self.rol == 'admin':
            admin_group, _ = Group.objects.get_or_create(name='Administrators')
            self.groups.add(admin_group)
        elif self.rol == 'manager':
            manager_group, _ = Group.objects.get_or_create(name='Managers')
            self.groups.add(manager_group)
        elif self.rol == 'staff':
            staff_group, _ = Group.objects.get_or_create(name='Staff')
            self.groups.add(staff_group)
        elif self.rol == 'user':
            users_group, _ = Group.objects.get_or_create(name='Users')
            self.groups.add(users_group)

    def __str__(self):
        return f"{self.username} - {self.get_rol_display()}"
    
    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        ordering = ['username']

class Cliente(models.Model):
    nombre = models.CharField(max_length=200)
    apellido = models.CharField(max_length=200)
    dni = models.CharField(max_length=20, unique=True)
    telefono = models.CharField(max_length=20, blank=True, null=True)
    direccion = models.CharField(max_length=200, blank=True, null=True)
    fecha_de_registro = models.DateField(auto_now_add=True, blank=True, null=True)

    def __str__(self):
        return f"{self.nombre} {self.apellido} - DNI: {self.dni}"
    
    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['apellido', 'nombre']