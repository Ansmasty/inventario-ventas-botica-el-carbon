from django.db import models
from django.contrib.auth.models import AbstractUser
import re
# Create your models here.

class Usuario(AbstractUser):
    ROL_CHOICES = [
        ('admin', 'Administrador'),
        ('vendedor', 'Vendedor'),
    ]

    rol = models.CharField(max_length=10, choices=ROL_CHOICES, default='vendedor')
    is_admin = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if self.rol == 'admin':
            self.is_admin = True
            self.is_staff = True 
            self.is_superuser = True
        elif self.rol == 'vendedor':
            self.is_admin = False
            self.is_staff = True
            self.is_superuser = False
        else:
            self.is_admin = False
            self.is_staff = False
            self.is_superuser = False
        super().save(*args, **kwargs)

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

    def clean_dni(self):
        """Limpia y estandariza el formato del RUT/DNI"""
        if self.dni:
            # Remover puntos, espacios y guiones
            cleaned = re.sub(r'[.\s-]', '', self.dni.upper())
            # Añadir guión antes del último dígito si no existe
            if len(cleaned) >= 2 and '-' not in cleaned:
                cleaned = cleaned[:-1] + '-' + cleaned[-1]
            self.dni = cleaned

    def save(self, *args, **kwargs):
        self.clean_dni()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nombre} {self.apellido} - RUT: {self.dni}"
    
    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"
    
    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['apellido', 'nombre']