from django.urls import path
from . import views

app_name = 'ventas'

urlpatterns = [
    path('', views.dashboard_ventas, name='dashboard'),
    path('nueva/', views.formulario_ventas, name='formulario_ventas'),
    path('registrar-cliente/', views.registrar_cliente, name='registrar_cliente'),
]