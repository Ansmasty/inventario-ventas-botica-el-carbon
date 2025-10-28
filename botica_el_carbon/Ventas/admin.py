from django.contrib import admin
from .models import Venta, DetalleVenta, LogVenta
# Register your models here.
admin.site.register(Venta)
admin.site.register(DetalleVenta)
admin.site.register(LogVenta)