from django.contrib import admin
from .models import Producto, EntradaStock

# Register your models here.

admin.site.register(Producto)
admin.site.register(EntradaStock)