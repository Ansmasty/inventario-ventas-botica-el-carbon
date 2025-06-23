from django.contrib import admin
from .models import Producto, EntradaStock, Laboratorio, Proveedor

# Register your models here.

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['Nombre', 'Codigo_de_Barras', 'Laboratorio', 'Stock', 'Precio']
    search_fields = ['Nombre', 'Codigo_de_Barras', 'Laboratorio']
    list_filter = ['Laboratorio', 'Proveedor']

@admin.register(EntradaStock)
class EntradaStockAdmin(admin.ModelAdmin):
    list_display = ['producto', 'cantidad', 'fecha', 'proveedor']
    list_filter = ['fecha', 'proveedor']

@admin.register(Laboratorio)
class LaboratorioAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'telefono', 'email', 'fecha_registro']
    search_fields = ['nombre']

@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'rut', 'telefono', 'email', 'fecha_registro']
    search_fields = ['nombre', 'rut']