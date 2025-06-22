from django.core.management.base import BaseCommand
from Usuarios.groups import create_default_groups

class Command(BaseCommand):
    help = 'Configura los grupos y permisos predeterminados del sistema'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE('Configurando grupos y permisos...'))
        try:
            create_default_groups()
            self.stdout.write(self.style.SUCCESS('¡Grupos y permisos configurados correctamente!'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {e}'))