from django.core.management.base import BaseCommand
from Usuarios.models import Usuario
from rest_framework.decorators import action
from django.conf import settings

class Command(BaseCommand):
    help = 'Crea usuarios de prueba para el sistema'

    def handle(self, *args, **options):
        # Crear usuario administrador
        if not Usuario.objects.filter(username='admin').exists():
            admin = Usuario.objects.create_user(
                username='admin',
                email='admin@example.com',
                password='Admin123!',
                first_name='Admin',
                last_name='User',
                rol='admin'
            )
            self.stdout.write(self.style.SUCCESS(f'Usuario administrador creado: {admin.username}'))
        else:
            self.stdout.write(self.style.WARNING('El usuario admin ya existe'))

        # Crear usuario gerente
        if not Usuario.objects.filter(username='manager').exists():
            manager = Usuario.objects.create_user(
                username='manager',
                email='manager@example.com',
                password='Manager123!',
                first_name='Manager',
                last_name='User',
                rol='manager'
            )
            self.stdout.write(self.style.SUCCESS(f'Usuario gerente creado: {manager.username}'))
        else:
            self.stdout.write(self.style.WARNING('El usuario manager ya existe'))

        # Crear usuario staff
        if not Usuario.objects.filter(username='staff').exists():
            staff = Usuario.objects.create_user(
                username='staff',
                email='staff@example.com',
                password='Staff123!',
                first_name='Staff',
                last_name='User',
                rol='staff'
            )
            self.stdout.write(self.style.SUCCESS(f'Usuario staff creado: {staff.username}'))
        else:
            self.stdout.write(self.style.WARNING('El usuario staff ya existe'))

        # Crear usuario regular
        if not Usuario.objects.filter(username='usuario').exists():
            user = Usuario.objects.create_user(
                username='usuario',
                email='usuario@example.com',
                password='Usuario123!',
                first_name='Usuario',
                last_name='Regular',
                rol='user'
            )
            self.stdout.write(self.style.SUCCESS(f'Usuario regular creado: {user.username}'))
        else:
            self.stdout.write(self.style.WARNING('El usuario regular ya existe'))