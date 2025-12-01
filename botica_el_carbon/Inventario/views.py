from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, F, Sum, Count
from django.core.paginator import Paginator
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Producto, EntradaStock, Laboratorio, Proveedor
from .forms import ProductoForm, EntradaStockForm, LaboratorioForm, ProveedorForm

def dashboard_inventario(request):
    """Vista del dashboard principal del inventario"""
    from Ventas.models import Venta
    from Usuarios.models import Cliente
    
    # Debug: Verificar si hay ventas en la base de datos
    print(f"Total de ventas en BD: {Venta.objects.count()}")
    print(f"Ventas completadas: {Venta.objects.filter(estado='completada').count()}")
    
    # Métricas básicas
    total_productos = Producto.objects.count()
    productos_criticos = Producto.objects.filter(Stock__lte=F('Stock_Critico')).count()
    productos_sin_stock = Producto.objects.filter(Stock=0).count()
    total_proveedores = Proveedor.objects.count()
    total_laboratorios = Laboratorio.objects.count()
    total_clientes = Cliente.objects.count()
    
    # Métricas de ventas del día
    hoy = timezone.now().date()
    print(f"Fecha de hoy: {hoy}")
    
    ventas_hoy = Venta.objects.filter(
        fecha__date=hoy,
        estado='completada'
    )
    print(f"Ventas de hoy encontradas: {ventas_hoy.count()}")
    
    # Intentar sin filtro de fecha primero para ver si hay datos
    todas_ventas_completadas = Venta.objects.filter(estado='completada')
    if todas_ventas_completadas.exists():
        ultima_venta = todas_ventas_completadas.latest('fecha')
        print(f"Última venta: {ultima_venta.fecha}, Total: {ultima_venta.total}")
    
    ventas_del_dia_monto = ventas_hoy.aggregate(total=Sum('total'))['total'] or 0
    ventas_del_dia_cantidad = ventas_hoy.count()
    
    print(f"Monto del día: {ventas_del_dia_monto}, Cantidad: {ventas_del_dia_cantidad}")
    
    # También agregar un fallback para mostrar ventas de los últimos 7 días si no hay de hoy
    if ventas_del_dia_cantidad == 0:
        hace_7_dias = hoy - timedelta(days=7)
        ventas_recientes_fallback = Venta.objects.filter(
            fecha__date__gte=hace_7_dias,
            estado='completada'
        ).order_by('-fecha')[:5]
    else:
        ventas_recientes_fallback = []
    
    # Métricas del mes actual
    primer_dia_mes = hoy.replace(day=1)
    ventas_mes = Venta.objects.filter(
        fecha__date__gte=primer_dia_mes,
        fecha__date__lte=hoy,
        estado='completada'
    )
    ventas_del_mes_monto = ventas_mes.aggregate(total=Sum('total'))['total'] or 0
    ventas_del_mes_cantidad = ventas_mes.count()
    
    # Productos que vencen en 30 días
    fecha_limite = hoy + timedelta(days=30)
    productos_por_vencer = Producto.objects.filter(
        Fecha_de_Vencimiento__isnull=False,
        Fecha_de_Vencimiento__lte=fecha_limite,
        Fecha_de_Vencimiento__gt=hoy,
        Stock__gt=0
    ).count()
    
    # Productos ya vencidos
    productos_vencidos = Producto.objects.filter(
        Fecha_de_Vencimiento__isnull=False,
        Fecha_de_Vencimiento__lt=hoy,
        Stock__gt=0
    ).count()
    
    # Productos agregados recientemente
    productos_recientes = Producto.objects.order_by('-fecha_creacion')[:5]
    
    # Entradas de stock recientes  
    entradas_recientes = EntradaStock.objects.order_by('-fecha')[:5]
    
    # Ventas recientes del día
    ventas_recientes = Venta.objects.filter(
        fecha__date=hoy
    ).order_by('-fecha')[:5]
    
    # Solo mostrar un mensaje por tipo de alerta (solo en GET, no en AJAX)
    if request.method == 'GET' and not request.headers.get('X-Requested-With'):
        # Verificar stock crítico y mostrar advertencia (solo una vez)
        if productos_criticos > 0:
            messages.warning(request, 
                f"¡Atención! Hay {productos_criticos} productos con stock crítico.")
        
        # Verificar productos vencidos (solo una vez)
        if productos_vencidos > 0:
            messages.error(request, 
                f"¡Alerta! Hay {productos_vencidos} productos vencidos con stock disponible.")
        
        # Verificar productos por vencer (solo una vez)
        if productos_por_vencer > 0:
            messages.info(request, 
                f"Información: {productos_por_vencer} productos vencen en los próximos 30 días.")
    
    context = {
        # Métricas básicas
        'total_productos': total_productos,
        'productos_criticos': productos_criticos,
        'productos_sin_stock': productos_sin_stock,
        'total_proveedores': total_proveedores,
        'total_laboratorios': total_laboratorios,
        'total_clientes': total_clientes,
        
        # Métricas de ventas
        'ventas_del_dia_monto': ventas_del_dia_monto,
        'ventas_del_dia_cantidad': ventas_del_dia_cantidad,
        'ventas_del_mes_monto': ventas_del_mes_monto,
        'ventas_del_mes_cantidad': ventas_del_mes_cantidad,
        
        # Métricas de vencimiento
        'productos_por_vencer': productos_por_vencer,
        'productos_vencidos': productos_vencidos,
        
        # Datos para tablas
        'productos_recientes': productos_recientes,
        'entradas_recientes': entradas_recientes,
        'ventas_recientes': ventas_recientes,
        'ventas_recientes_fallback': ventas_recientes_fallback,
    }
    
    return render(request, 'Inventario/dashboard_inventario.html', context)

def lista_productos(request):
    """Vista para listar todos los productos con búsqueda y paginación"""
    search = request.GET.get('search', '')
    productos = Producto.objects.all()
    
    if search:
        productos = productos.filter(
            Q(Nombre__icontains=search) |
            Q(Codigo_de_Barras__icontains=search) |
            Q(Laboratorio__icontains=search) |
            Q(Genérico__icontains=search) |
            Q(Proveedor__icontains=search)
        )
    
    # Verificar productos con stock crítico
    productos_criticos_count = productos.filter(Stock__lte=F('Stock_Critico')).count()
    if productos_criticos_count > 0:
        messages.info(request, 
            f"En esta lista hay {productos_criticos_count} productos con stock crítico. "
            f"Revisa la sección de Stock Crítico para más detalles.")
    
    # Paginación
    paginator = Paginator(productos, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'Inventario/lista_productos.html', {
        'page_obj': page_obj,
        'search': search,
        'total_productos': productos.count(),
        'productos_criticos_count': productos_criticos_count
    })

def crear_producto(request):
    """Vista para crear un nuevo producto"""
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            producto = form.save()
            messages.success(request, f'Producto "{producto.Nombre}" creado exitosamente.')
            return redirect('inventario:lista_productos')
        else:
            messages.error(request, 'Por favor, corrige los errores en el formulario.')
    else:
        form = ProductoForm()
    
    return render(request, 'Inventario/crear_producto.html', {'form': form})

def editar_producto(request, pk):
    """Vista para editar un producto existente"""
    producto = get_object_or_404(Producto, pk=pk)
    
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            producto = form.save()
            messages.success(request, f'Producto "{producto.Nombre}" actualizado exitosamente.')
            return redirect('inventario:detalle_producto', pk=producto.pk)
        else:
            messages.error(request, 'Por favor, corrige los errores en el formulario.')
    else:
        form = ProductoForm(instance=producto)
    
    return render(request, 'Inventario/editar_producto.html', {
        'form': form,
        'producto': producto
    })

def eliminar_producto(request, pk):
    """Vista para eliminar un producto"""
    producto = get_object_or_404(Producto, pk=pk)
    
    if request.method == 'POST':
        nombre = producto.Nombre
        producto.delete()
        messages.success(request, f'Producto "{nombre}" eliminado exitosamente.')
        return redirect('inventario:lista_productos')
    
    return render(request, 'Inventario/eliminar_producto.html', {'producto': producto})

def detalle_producto(request, pk):
    """Vista para ver el detalle de un producto"""
    producto = get_object_or_404(Producto, pk=pk)
    entradas = EntradaStock.objects.filter(producto=producto).order_by('-fecha')[:10]
    
    return render(request, 'Inventario/detalle_producto.html', {
        'producto': producto,
        'entradas': entradas
    })

def entrada_stock(request, pk=None):
    """Vista para registrar entrada de stock"""
    producto = None
    if pk:
        producto = get_object_or_404(Producto, pk=pk)
    
    if request.method == 'POST':
        form = EntradaStockForm(request.POST)
        if form.is_valid():
            entrada = form.save()
            messages.success(request, 
                f'Entrada de stock registrada exitosamente para "{entrada.producto.Nombre}". '
                f'Stock actualizado: {entrada.producto.Stock} unidades. '
                f'Total invertido: ${entrada.precio_total}.'
            )
            return redirect('inventario:entrada_stock')
        else:
            messages.error(request, 'Por favor, corrige los errores en el formulario.')
    else:
        initial_data = {}
        if producto:
            initial_data['producto'] = producto
        form = EntradaStockForm(initial=initial_data)
    
    # Obtener las últimas 10 entradas de stock para mostrar en la tabla
    entradas_recientes = EntradaStock.objects.select_related('producto', 'proveedor').order_by('-fecha')[:10]
    
    return render(request, 'Inventario/entrada_stock.html', {
        'form': form,
        'producto': producto,
        'entradas_recientes': entradas_recientes
    })

def productos_stock_critico(request):
    """Vista para mostrar productos con stock crítico"""
    productos = Producto.objects.filter(
        Stock__lte=F('Stock_Critico')
    ).order_by('Stock')
    
    # Agregar información adicional para cada producto
    productos_con_info = []
    for producto in productos:
        diferencia = producto.Stock_Critico - producto.Stock
        porcentaje_critico = (producto.Stock / producto.Stock_Critico * 100) if producto.Stock_Critico > 0 else 0
        
        productos_con_info.append({
            'producto': producto,
            'diferencia': diferencia,
            'porcentaje_critico': round(porcentaje_critico, 1),
            'urgencia': 'alta' if producto.Stock == 0 else 'media' if porcentaje_critico < 50 else 'baja'
        })
    
    return render(request, 'Inventario/stock_critico.html', {
        'productos_con_info': productos_con_info,
        'total_criticos': len(productos_con_info)
    })

def productos_sin_stock(request):
    """Vista para mostrar productos sin stock"""
    productos = Producto.objects.filter(Stock=0).order_by('Nombre')
    
    return render(request, 'Inventario/sin_stock.html', {
        'productos': productos,
        'total_sin_stock': productos.count()
    })

def buscar_producto_ajax(request):
    """Vista AJAX para búsqueda de productos"""
    term = request.GET.get('term', '')
    productos = Producto.objects.filter(
        Q(Nombre__icontains=term) |
        Q(Codigo_de_Barras__icontains=term)
    )[:10]
    
    results = []
    for producto in productos:
        results.append({
            'id': producto.id,
            'label': f"{producto.Nombre} - {producto.Codigo_de_Barras}",
            'value': producto.Nombre,
            'precio': float(producto.Precio),
            'stock': producto.Stock,
            'estado_stock': producto.stock_estado
        })
    
    return JsonResponse(results, safe=False)

def carga_masiva_productos(request):
    """Vista para carga masiva de productos"""
    if request.method == 'POST':
        # Aquí implementaremos la lógica de carga masiva más adelante
        messages.info(request, 'Funcionalidad de carga masiva en desarrollo.')
        return redirect('inventario:lista_productos')
    
    return render(request, 'Inventario/carga_masiva.html', {})

# === NUEVAS VISTAS PARA LABORATORIOS ===

def crear_laboratorio(request):
    """Vista para crear un nuevo laboratorio"""
    if request.method == 'POST':
        form = LaboratorioForm(request.POST)
        if form.is_valid():
            laboratorio = form.save()
            messages.success(request, f'Laboratorio "{laboratorio.nombre}" creado exitosamente.')
            
            # Si es una petición AJAX del modal
            if request.GET.get('modal') == '1' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'laboratorio': {
                        'id': laboratorio.id,
                        'nombre': laboratorio.nombre
                    }
                })
            return redirect('inventario:lista_laboratorios')
        else:
            # Si es una petición AJAX del modal con errores
            if request.GET.get('modal') == '1' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'errors': form.errors
                })
            messages.error(request, 'Por favor, corrige los errores en el formulario.')
    else:
        form = LaboratorioForm()
    
    # Si es una petición del modal, devolver solo el template del modal
    if request.GET.get('modal') == '1':
        return render(request, 'Inventario/modals/crear_laboratorio_modal.html', {'form': form})
    
    # Si es una petición normal, devolver la página completa
    return render(request, 'Inventario/crear_laboratorio.html', {'form': form})

def lista_laboratorios(request):
    """Vista para listar laboratorios"""
    laboratorios = Laboratorio.objects.all().order_by('-fecha_registro')
    return render(request, 'Inventario/lista_laboratorios.html', {
        'laboratorios': laboratorios
    })

def buscar_laboratorio_ajax(request):
    """Vista AJAX para búsqueda de laboratorios"""
    term = request.GET.get('term', '')
    
    if term:
        laboratorios = Laboratorio.objects.filter(
            nombre__icontains=term
        )[:5]
    else:
        # Si no hay término de búsqueda, mostrar los 5 más recientes
        laboratorios = Laboratorio.objects.order_by('-fecha_registro')[:5]
    
    results = []
    for laboratorio in laboratorios:
        results.append({
            'id': laboratorio.id,
            'nombre': laboratorio.nombre,
            'value': laboratorio.nombre
        })
    
    return JsonResponse(results, safe=False)

# === NUEVAS VISTAS PARA PROVEEDORES ===

def crear_proveedor(request):
    """Vista para crear un nuevo proveedor"""
    if request.method == 'POST':
        form = ProveedorForm(request.POST)
        if form.is_valid():
            proveedor = form.save()
            messages.success(request, f'Proveedor "{proveedor.nombre}" creado exitosamente.')
            
            # Si es una petición AJAX del modal
            if request.GET.get('modal') == '1' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'proveedor': {
                        'id': proveedor.id,
                        'nombre': proveedor.nombre
                    }
                })
            return redirect('inventario:lista_proveedores')
        else:
            # Si es una petición AJAX del modal con errores
            if request.GET.get('modal') == '1' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'errors': form.errors
                })
            messages.error(request, 'Por favor, corrige los errores en el formulario.')
    else:
        form = ProveedorForm()
    
    # Si es una petición del modal, devolver solo el template del modal
    if request.GET.get('modal') == '1':
        return render(request, 'Inventario/modals/crear_proveedor_modal.html', {'form': form})
    
    # Si es una petición normal, devolver la página completa
    return render(request, 'Inventario/crear_proveedor.html', {'form': form})

def lista_proveedores(request):
    """Vista para listar proveedores"""
    proveedores = Proveedor.objects.all().order_by('-fecha_registro')
    return render(request, 'Inventario/lista_proveedores.html', {
        'proveedores': proveedores
    })

def buscar_proveedor_ajax(request):
    """Vista AJAX para búsqueda de proveedores"""
    term = request.GET.get('term', '')
    
    if term:
        proveedores = Proveedor.objects.filter(
            nombre__icontains=term
        )[:5]
    else:
        # Si no hay término de búsqueda, mostrar los 5 más recientes
        proveedores = Proveedor.objects.order_by('-fecha_registro')[:5]
    
    results = []
    for proveedor in proveedores:
        results.append({
            'id': proveedor.id,
            'nombre': proveedor.nombre,
            'value': proveedor.nombre
        })
    
    return JsonResponse(results, safe=False)

def producto_info_ajax(request, pk):
    """Vista AJAX para obtener información del producto y sus proveedores"""
    try:
        producto = get_object_or_404(Producto, pk=pk)
        
        # Obtener proveedores a través de la relación M2M
        proveedores_m2m = []
        for proveedor_rel in producto.proveedores.all():
            proveedores_m2m.append({
                'id': proveedor_rel.id,
                'nombre': proveedor_rel.nombre
            })
        
        # Si no hay proveedores en la relación M2M pero sí en el campo legacy, buscar por nombre
        if not proveedores_m2m and producto.Proveedor:
            proveedor_legacy = Proveedor.objects.filter(nombre__icontains=producto.Proveedor).first()
            if proveedor_legacy:
                proveedores_m2m = [{'id': proveedor_legacy.id, 'nombre': proveedor_legacy.nombre}]
        
        # Obtener laboratorios a través de la relación M2M
        laboratorios_m2m = []
        for laboratorio_rel in producto.laboratorios.all():
            laboratorios_m2m.append({
                'id': laboratorio_rel.id,
                'nombre': laboratorio_rel.nombre
            })
        
        # Si no hay laboratorios en la relación M2M pero sí en el campo legacy, buscar por nombre
        if not laboratorios_m2m and producto.Laboratorio:
            laboratorio_legacy = Laboratorio.objects.filter(nombre__icontains=producto.Laboratorio).first()
            if laboratorio_legacy:
                laboratorios_m2m = [{'id': laboratorio_legacy.id, 'nombre': laboratorio_legacy.nombre}]
        
        return JsonResponse({
            'success': True,
            'producto': {
                'id': producto.id,
                'nombre': producto.Nombre,
                'codigo': producto.Codigo_de_Barras,
                'stock': producto.Stock,
                'stock_critico': producto.Stock_Critico,
                'precio': float(producto.Precio),
                'laboratorio_principal': producto.laboratorio_principal,
                'proveedor_principal': producto.proveedor_principal,
            },
            'proveedores': proveedores_m2m,
            'laboratorios': laboratorios_m2m
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        })

def check_stock_status(request):
    """Vista AJAX para verificar estado del stock"""
    productos_criticos = Producto.objects.filter(Stock__lte=F('Stock_Critico')).count()
    productos_sin_stock = Producto.objects.filter(Stock=0).count()
    
    return JsonResponse({
        'critical_count': productos_criticos,
        'no_stock_count': productos_sin_stock,
        'status': 'critical' if productos_criticos > 0 else 'normal'
    })

def productos_por_vencer(request):
    """Vista para mostrar productos que vencen en los próximos 30 días"""
    from datetime import timedelta
    
    hoy = timezone.now().date()
    fecha_limite = hoy + timedelta(days=30)
    
    productos = Producto.objects.filter(
        Fecha_de_Vencimiento__isnull=False,
        Fecha_de_Vencimiento__lte=fecha_limite,
        Fecha_de_Vencimiento__gt=hoy,
        Stock__gt=0
    ).order_by('Fecha_de_Vencimiento')
    
    # Agregar información adicional para cada producto
    productos_con_info = []
    for producto in productos:
        dias_restantes = (producto.Fecha_de_Vencimiento - hoy).days
        
        if dias_restantes <= 7:
            urgencia = 'muy_alta'
            color = 'red'
        elif dias_restantes <= 15:
            urgencia = 'alta'
            color = 'orange'
        else:
            urgencia = 'media'
            color = 'yellow'
        
        productos_con_info.append({
            'producto': producto,
            'dias_restantes': dias_restantes,
            'urgencia': urgencia,
            'color': color
        })
    
    return render(request, 'Inventario/productos_por_vencer.html', {
        'productos_con_info': productos_con_info,
        'total_por_vencer': len(productos_con_info)
    })

def productos_vencidos(request):
    """Vista para mostrar productos vencidos con stock"""
    hoy = timezone.now().date()
    
    productos = Producto.objects.filter(
        Fecha_de_Vencimiento__isnull=False,
        Fecha_de_Vencimiento__lt=hoy,
        Stock__gt=0
    ).order_by('Fecha_de_Vencimiento')
    
    # Agregar información adicional para cada producto
    productos_con_info = []
    for producto in productos:
        dias_vencido = (hoy - producto.Fecha_de_Vencimiento).days
        valor_perdido = float(producto.Precio) * producto.Stock
        
        productos_con_info.append({
            'producto': producto,
            'dias_vencido': dias_vencido,
            'valor_perdido': valor_perdido
        })
    
    return render(request, 'Inventario/productos_vencidos.html', {
        'productos_con_info': productos_con_info,
        'total_vencidos': len(productos_con_info)
    })
