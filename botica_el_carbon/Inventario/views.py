from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Producto, EntradaStock
from .forms import ProductoForm, EntradaStockForm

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
            return redirect('inventario:lista_productos')  # Corregido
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
            return redirect('inventario:detalle_producto', pk=producto.pk)  # Corregido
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
        return redirect('inventario:lista_productos')  # Corregido
    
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
            messages.success(request, f'Entrada de stock registrada para "{entrada.producto.Nombre}". Stock actualizado a {entrada.producto.Stock} unidades.')
            return redirect('inventario:detalle_producto', pk=entrada.producto.pk)  # Corregido
        else:
            messages.error(request, 'Por favor, corrige los errores en el formulario.')
    else:
        initial_data = {}
        if producto:
            initial_data['producto'] = producto
        form = EntradaStockForm(initial=initial_data)
    
    return render(request, 'Inventario/entrada_stock.html', {
        'form': form,
        'producto': producto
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

# Nueva vista para carga masiva
def carga_masiva_productos(request):
    """Vista para carga masiva de productos"""
    if request.method == 'POST':
        # Aquí implementaremos la lógica de carga masiva más adelante
        messages.info(request, 'Funcionalidad de carga masiva en desarrollo.')
        return redirect('inventario:lista_productos')
    
    return render(request, 'Inventario/carga_masiva.html')
