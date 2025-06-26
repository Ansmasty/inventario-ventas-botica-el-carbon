from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Producto, EntradaStock, Laboratorio, Proveedor
from .forms import ProductoForm, EntradaStockForm, LaboratorioForm, ProveedorForm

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
    
    # Paginación
    paginator = Paginator(productos, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'Inventario/lista_productos.html', {
        'page_obj': page_obj,
        'search': search,
        'total_productos': productos.count()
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
    productos = Producto.objects.extra(
        where=["Stock <= Stock_Critico"]
    ).order_by('Stock')
    
    return render(request, 'Inventario/stock_critico.html', {
        'productos': productos,
        'total_criticos': productos.count()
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

def dashboard_inventario(request):
    """Vista del dashboard principal del inventario"""
    total_productos = Producto.objects.count()
    productos_criticos = Producto.objects.extra(where=["Stock <= Stock_Critico"]).count()
    productos_sin_stock = Producto.objects.filter(Stock=0).count()
    
    # Productos agregados recientemente
    productos_recientes = Producto.objects.order_by('-id')[:5]
    
    # Entradas de stock recientes
    entradas_recientes = EntradaStock.objects.order_by('-fecha')[:5]
    
    context = {
        'total_productos': total_productos,
        'productos_criticos': productos_criticos,
        'productos_sin_stock': productos_sin_stock,
        'productos_recientes': productos_recientes,
        'entradas_recientes': entradas_recientes,
    }
    
    return render(request, 'Inventario/dashboard_inventario.html', context)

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
        return render(request, 'Inventario/modal_crear_laboratorio.html', {'form': form})
    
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
        return render(request, 'Inventario/modal_crear_proveedor.html', {'form': form})
    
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
        
        # Obtener proveedores relacionados (tanto de la relación M2M como del campo legacy)
        proveedores_m2m = list(producto.proveedores.values('id', 'nombre'))
        
        # Si no hay proveedores en la relación M2M pero sí en el campo legacy, buscar por nombre
        if not proveedores_m2m and producto.Proveedor:
            proveedor_legacy = Proveedor.objects.filter(nombre__icontains=producto.Proveedor).first()
            if proveedor_legacy:
                proveedores_m2m = [{'id': proveedor_legacy.id, 'nombre': proveedor_legacy.nombre}]
        
        # Obtener laboratorios relacionados
        laboratorios_m2m = list(producto.laboratorios.values('id', 'nombre'))
        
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
