from django.urls import path
from . import views

app_name = 'inventario'

urlpatterns = [
    # URLs principales
    path('', views.dashboard_inventario, name='dashboard'),
    path('productos/', views.lista_productos, name='lista_productos'),
    path('productos/crear/', views.crear_producto, name='crear_producto'),
    path('productos/<int:pk>/', views.detalle_producto, name='detalle_producto'),
    path('productos/<int:pk>/editar/', views.editar_producto, name='editar_producto'),
    path('productos/<int:pk>/eliminar/', views.eliminar_producto, name='eliminar_producto'),
    
    # URLs para stock
    path('entrada-stock/', views.entrada_stock, name='entrada_stock'),
    path('entrada-stock/<int:pk>/', views.entrada_stock, name='entrada_stock_producto'),
    path('stock-critico/', views.productos_stock_critico, name='stock_critico'),
    path('sin-stock/', views.productos_sin_stock, name='sin_stock'),
    
    # URLs para vencimiento
    path('productos-por-vencer/', views.productos_por_vencer, name='productos_por_vencer'),
    path('productos-vencidos/', views.productos_vencidos, name='productos_vencidos'),
    
    # URLs AJAX
    path('check-stock-status/', views.check_stock_status, name='check_stock_status'),
    path('buscar-producto-ajax/', views.buscar_producto_ajax, name='buscar_producto_ajax'),
    path('producto-info/<int:pk>/', views.producto_info_ajax, name='producto_info_ajax'),
    
    # URLs para laboratorios
    path('laboratorios/', views.lista_laboratorios, name='lista_laboratorios'),
    path('laboratorios/crear/', views.crear_laboratorio, name='crear_laboratorio'),
    path('buscar-laboratorio-ajax/', views.buscar_laboratorio_ajax, name='buscar_laboratorio_ajax'),
    
    # URLs para proveedores
    path('proveedores/', views.lista_proveedores, name='lista_proveedores'),
    path('proveedores/crear/', views.crear_proveedor, name='crear_proveedor'),
    path('buscar-proveedor-ajax/', views.buscar_proveedor_ajax, name='buscar_proveedor_ajax'),
    
    # Otras URLs
    path('carga-masiva/', views.carga_masiva_productos, name='carga_masiva'),
    path('reportes/', views.dashboard_inventario, name='reportes'),
]