from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_inventario, name='dashboard_inventario'),
    path('productos/', views.lista_productos, name='lista_productos'),
    path('productos/crear/', views.crear_producto, name='crear_producto'),
    path('productos/<int:pk>/', views.detalle_producto, name='detalle_producto'),
    path('productos/<int:pk>/editar/', views.editar_producto, name='editar_producto'),
    path('productos/<int:pk>/eliminar/', views.eliminar_producto, name='eliminar_producto'),
    path('entrada-stock/', views.entrada_stock, name='entrada_stock'),
    path('entrada-stock/<int:pk>/', views.entrada_stock, name='entrada_stock_producto'),
    path('stock-critico/', views.productos_stock_critico, name='stock_critico'),
    path('sin-stock/', views.productos_sin_stock, name='sin_stock'),
    path('buscar-ajax/', views.buscar_producto_ajax, name='buscar_producto_ajax'),
]