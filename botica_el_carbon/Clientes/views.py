from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from Usuarios.models import Cliente
from .forms import ClienteForm

# Función helper para verificar si es administrador
def es_administrador(user):
    return user.is_authenticated and user.rol == 'admin'

@login_required
def lista_clientes(request):
    """Vista para listar todos los clientes con búsqueda y paginación"""
    search = request.GET.get('search', '')
    clientes_list = Cliente.objects.all()
    
    if search:
        clientes_list = clientes_list.filter(
            Q(nombre__icontains=search) |
            Q(apellido__icontains=search) |
            Q(dni__icontains=search) |
            Q(telefono__icontains=search)
        )
    
    paginator = Paginator(clientes_list, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search': search,
        'total_clientes': Cliente.objects.count(),
    }
    
    return render(request, 'Clientes/lista_clientes.html', context)

@login_required
def crear_cliente(request):
    """Vista para crear un nuevo cliente"""
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            cliente = form.save()
            messages.success(request, f'Cliente "{cliente.nombre_completo}" creado exitosamente.')
            return redirect('clientes:lista_clientes')
        else:
            messages.error(request, 'Por favor, corrige los errores en el formulario.')
    else:
        form = ClienteForm()
    
    return render(request, 'Clientes/crear_cliente.html', {'form': form})

@login_required
@user_passes_test(es_administrador)
def editar_cliente(request, pk):
    """Vista para editar un cliente existente"""
    cliente = get_object_or_404(Cliente, pk=pk)
    
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            cliente = form.save()
            messages.success(request, f'Cliente "{cliente.nombre_completo}" actualizado exitosamente.')
            return redirect('clientes:lista_clientes')
        else:
            messages.error(request, 'Por favor, corrige los errores en el formulario.')
    else:
        form = ClienteForm(instance=cliente)
    
    return render(request, 'Clientes/editar_cliente.html', {'form': form, 'cliente': cliente})

@login_required
def detalle_cliente(request, pk):
    """Vista para ver el detalle de un cliente"""
    cliente = get_object_or_404(Cliente, pk=pk)
    
    # Obtener las últimas compras del cliente
    from Ventas.models import Venta
    ventas_recientes = Venta.objects.filter(cliente=cliente).order_by('-fecha')[:10]
    
    context = {
        'cliente': cliente,
        'ventas_recientes': ventas_recientes,
    }
    
    return render(request, 'Clientes/detalle_cliente.html', context)

@login_required
@user_passes_test(es_administrador)
def eliminar_cliente(request, pk):
    """Vista para eliminar un cliente"""
    cliente = get_object_or_404(Cliente, pk=pk)
    
    if request.method == 'POST':
        # Verificar si el cliente tiene ventas asociadas
        from Ventas.models import Venta
        if Venta.objects.filter(cliente=cliente).exists():
            messages.error(request, f'No se puede eliminar el cliente "{cliente.nombre_completo}" porque tiene ventas asociadas.')
            return redirect('clientes:lista_clientes')
        
        nombre = cliente.nombre_completo
        cliente.delete()
        messages.success(request, f'Cliente "{nombre}" eliminado exitosamente.')
        return redirect('clientes:lista_clientes')
    
    return render(request, 'Clientes/eliminar_cliente.html', {'cliente': cliente})

@login_required
def buscar_cliente_ajax(request):
    """Vista AJAX para búsqueda de clientes"""
    term = request.GET.get('term', '')
    clientes = []
    
    if term:
        clientes_queryset = Cliente.objects.filter(
            Q(nombre__icontains=term) |
            Q(apellido__icontains=term) |
            Q(dni__icontains=term)
        )[:10]
        
        clientes = [
            {
                'id': cliente.id,
                'nombre_completo': cliente.nombre_completo,
                'dni': cliente.dni,
                'telefono': cliente.telefono or 'Sin teléfono',
            }
            for cliente in clientes_queryset
        ]
    
    return JsonResponse(clientes, safe=False)
