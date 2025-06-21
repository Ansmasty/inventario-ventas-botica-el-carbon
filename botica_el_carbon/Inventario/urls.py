from django.urls import path
from . import views

app_name = 'inventario'

urlpatterns = [
    path('', views.dashboard_inventario, name='dashboard'),
    path('productos/', views.dashboard_inventario, name='productos'),      # Placeholder
    path('entradas/', views.dashboard_inventario, name='entradas'),        # Placeholder
    path('salidas/', views.dashboard_inventario, name='salidas'),          # Placeholder
    path('reportes/', views.dashboard_inventario, name='reportes'),        # Placeholder
]