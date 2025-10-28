from django.urls import path
from . import views

app_name = 'ventas'

urlpatterns = [
    path('', views.dashboard_ventas, name='dashboard'),
    path('nueva/', views.formulario_ventas, name='formulario_ventas'),
    path('registrar-cliente/', views.registrar_cliente, name='registrar_cliente'),
    path('buscar-productos-ajax/', views.buscar_productos_ajax, name='buscar_productos_ajax'),
    path('procesar-venta/', views.procesar_venta, name='procesar_venta'),
    path('lista/', views.lista_ventas, name='lista_ventas'),
    path('detalle/<int:pk>/', views.detalle_venta, name='detalle_venta'),
    path('cancelar/<int:pk>/', views.cancelar_venta, name='cancelar_venta'),
]