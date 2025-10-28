from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.contrib import messages
from .forms import VentaForm, ClienteForm
from .models import Venta, DetalleVenta, LogVenta
from Inventario.models import Producto
from Usuarios.models import Cliente
import json

# Create your views here.
@login_required
def dashboard_ventas(request):
    return render(request, "Ventas/ventas.html")

@login_required
def formulario_ventas(request):
    form = VentaForm()
    cliente_form = ClienteForm()
    return render(request, "Ventas/formulario_ventas.html", {
        "form": form,
        "cliente_form": cliente_form
    })

@login_required
def registrar_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            cliente = form.save()
            return JsonResponse({
                'success': True,
                'cliente': {
                    'id': cliente.id,
                    'nombre': cliente.nombre,
                    'apellido': cliente.apellido,
                    'dni': cliente.dni,
                }
            })
        else:
            return JsonResponse({'success': False, 'errors': form.errors}, status=400)
    return JsonResponse({'success': False}, status=400)

@login_required
def buscar_productos_ajax(request):
    """Vista AJAX para búsqueda de productos en ventas"""
    term = request.GET.get('term', '')
    
    if term:
        productos = Producto.objects.filter(
            Nombre__icontains=term,
            Stock__gt=0  # Solo productos con stock
        ).order_by('Nombre')[:10]
    else:
        # Si no hay término de búsqueda, mostrar los 10 más recientes con stock
        productos = Producto.objects.filter(
            Stock__gt=0
        ).order_by('-fecha_creacion')[:10]
    
    results = []
    for producto in productos:
        results.append({
            'id': producto.id,
            'nombre': producto.Nombre,
            'codigo': producto.Codigo_de_Barras,
            'precio': float(producto.Precio),
            'stock': producto.Stock,
            'laboratorio': producto.laboratorio_principal,
        })
    
    return JsonResponse(results, safe=False)

@login_required
def procesar_venta(request):
    """Vista para procesar la venta"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            carrito = data.get('carrito', [])
            cliente_dni = data.get('cliente_dni', '')
            
            if not carrito:
                return JsonResponse({'success': False, 'error': 'El carrito está vacío'})
            
            with transaction.atomic():
                # Buscar o crear cliente
                cliente = None
                if cliente_dni:
                    try:
                        cliente = Cliente.objects.get(dni=cliente_dni)
                    except Cliente.DoesNotExist:
                        # Si no existe el cliente, crear uno genérico
                        cliente = Cliente.objects.create(
                            nombre='Cliente',
                            apellido='Genérico',
                            dni=cliente_dni
                        )
                
                # Crear la venta
                total = 0
                for item in carrito:
                    producto = get_object_or_404(Producto, id=item['id'])
                    
                    # Verificar stock disponible
                    if producto.Stock < item['cantidad']:
                        return JsonResponse({
                            'success': False, 
                            'error': f'Stock insuficiente para {producto.Nombre}. Stock disponible: {producto.Stock}'
                        })
                    
                    subtotal = item['cantidad'] * producto.Precio
                    total += subtotal
                
                # Crear la venta
                venta = Venta.objects.create(
                    cliente=cliente,
                    vendedor=request.user,
                    total=total,
                    numero_de_factura=f"VENTA-{Venta.objects.count() + 1:06d}",
                    notas=f"Venta realizada desde el sistema POS"
                )
                
                # Crear los detalles y actualizar stock
                for item in carrito:
                    producto = Producto.objects.get(id=item['id'])
                    
                    DetalleVenta.objects.create(
                        venta=venta,
                        producto=producto,
                        cantidad=item['cantidad'],
                        precio_unitario=producto.Precio,
                        subtotal=item['cantidad'] * producto.Precio
                    )
                    
                    # Actualizar stock
                    producto.Stock -= item['cantidad']
                    producto.save()
                
                # Crear log de creación
                LogVenta.objects.create(
                    venta=venta,
                    usuario=request.user,
                    accion='creacion',
                    descripcion=f'Venta creada por {request.user.get_full_name() or request.user.username}',
                    datos_adicionales={
                        'total': float(total),
                        'productos_count': len(carrito),
                        'cliente_dni': cliente_dni if cliente_dni else None
                    }
                )
                
                return JsonResponse({
                    'success': True,
                    'venta_id': venta.id,
                    'numero_factura': venta.numero_de_factura,
                    'total': float(venta.total)
                })
                
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'})

@login_required
def lista_ventas(request):
    """Vista para mostrar la lista de ventas"""
    ventas = Venta.objects.select_related('cliente', 'vendedor').prefetch_related(
        'detalles__producto'
    ).order_by('-fecha')
    
    return render(request, 'Ventas/lista_ventas.html', {
        'ventas': ventas
    })

@login_required
def detalle_venta(request, pk):
    """Vista para mostrar el detalle de una venta"""
    venta = get_object_or_404(
        Venta.objects.select_related('cliente', 'vendedor').prefetch_related(
            'detalles__producto'
        ), pk=pk
    )
    
    # Obtener logs de la venta
    logs_venta = LogVenta.objects.filter(venta=venta).select_related('usuario').order_by('-fecha')
    
    return render(request, 'Ventas/detalle_venta.html', {
        'venta': venta,
        'logs_venta': logs_venta
    })

@login_required
def cancelar_venta(request, pk):
    """Vista para cancelar una venta y hacer rollback del stock"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            motivo = data.get('motivo', '').strip()
            
            if not motivo:
                return JsonResponse({'success': False, 'error': 'El motivo es requerido'})
            
            venta = get_object_or_404(Venta, pk=pk)
            
            if venta.estado != 'completada':
                return JsonResponse({'success': False, 'error': 'Solo se pueden cancelar ventas completadas'})
            
            with transaction.atomic():
                # Restaurar stock de todos los productos
                productos_restaurados = []
                for detalle in venta.detalles.all():
                    producto = detalle.producto
                    stock_anterior = producto.Stock
                    producto.Stock += detalle.cantidad
                    producto.save()
                    
                    productos_restaurados.append({
                        'nombre': producto.Nombre,
                        'cantidad': detalle.cantidad,
                        'stock_anterior': stock_anterior,
                        'stock_nuevo': producto.Stock
                    })
                
                # Cambiar estado de la venta
                venta.estado = 'cancelada'
                venta.save()
                
                # Crear log de cancelación
                LogVenta.objects.create(
                    venta=venta,
                    usuario=request.user,
                    accion='cancelacion',
                    descripcion=f'Venta cancelada por {request.user.get_full_name() or request.user.username}. Motivo: {motivo}',
                    datos_adicionales={
                        'motivo': motivo,
                        'productos_restaurados': productos_restaurados,
                        'total_cancelado': float(venta.total)
                    }
                )
                
                return JsonResponse({
                    'success': True,
                    'message': f'Venta {venta.numero_de_factura} cancelada exitosamente. Stock restaurado.'
                })
                
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'})