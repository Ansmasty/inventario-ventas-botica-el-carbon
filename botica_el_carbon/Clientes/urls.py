from django.urls import path
from . import views

app_name = 'clientes'

urlpatterns = [
    # URLs principales
    path('', views.lista_clientes, name='lista_clientes'),
    path('crear/', views.crear_cliente, name='crear_cliente'),
    path('<int:pk>/', views.detalle_cliente, name='detalle_cliente'),
    path('<int:pk>/editar/', views.editar_cliente, name='editar_cliente'),
    path('<int:pk>/eliminar/', views.eliminar_cliente, name='eliminar_cliente'),
    
    # URLs AJAX
    path('buscar-ajax/', views.buscar_cliente_ajax, name='buscar_cliente_ajax'),
]