from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth.hashers import make_password
from .models import Usuario
from .forms import UsuarioForm, UsuarioEditForm
import json

def login_view(request):
    error = None
    mensaje = None
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            mensaje = "¡Inicio de sesión exitoso!"
            messages.success(request, f"Bienvenido, {user.get_full_name() or user.username}!")
            
            # Redirigir según el rol del usuario
            if user.rol == 'vendedor':
                return redirect('dashboard_vendedor')
            else:
                return redirect('inventario:dashboard')
        else:
            error = "Usuario o contraseña incorrectos."
    return render(request, "Usuarios/login.html", {"error": error, "mensaje": mensaje})

def logout_view(request):
    logout(request)
    return redirect('login')

# Decorador para verificar si es administrador
def es_administrador(user):
    return user.is_authenticated and user.rol == 'admin'

@login_required
def dashboard_vendedor(request):
    """Dashboard específico para vendedores - Solo acceso a ventas"""
    if request.user.rol != 'vendedor':
        return redirect('inventario:dashboard')
    return render(request, 'Usuarios/dashboard_vendedor.html')

@login_required
@user_passes_test(es_administrador)
def lista_usuarios(request):
    """Vista para listar todos los usuarios (solo administradores)"""
    search = request.GET.get('search', '')
    usuarios = Usuario.objects.all()
    
    if search:
        usuarios = usuarios.filter(
            Q(username__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(email__icontains=search)
        )
    
    # Paginación
    paginator = Paginator(usuarios, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'Usuarios/lista_usuarios.html', {
        'page_obj': page_obj,
        'search': search,
        'total_usuarios': usuarios.count()
    })

@login_required
@user_passes_test(es_administrador)
def crear_usuario(request):
    """Vista para crear un nuevo usuario"""
    if request.method == 'POST':
        form = UsuarioForm(request.POST)
        if form.is_valid():
            usuario = form.save(commit=False)
            usuario.password = make_password(form.cleaned_data['password'])
            usuario.save()
            messages.success(request, f'Usuario "{usuario.username}" creado exitosamente.')
            return redirect('lista_usuarios')
        else:
            messages.error(request, 'Por favor, corrige los errores en el formulario.')
    else:
        form = UsuarioForm()
    
    return render(request, 'Usuarios/crear_usuario.html', {'form': form})

@login_required
@user_passes_test(es_administrador)
def editar_usuario(request, pk):
    """Vista para editar un usuario existente"""
    usuario = get_object_or_404(Usuario, pk=pk)
    
    if request.method == 'POST':
        form = UsuarioEditForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save()
            messages.success(request, f'Usuario "{usuario.username}" actualizado exitosamente.')
            return redirect('lista_usuarios')
        else:
            messages.error(request, 'Por favor, corrige los errores en el formulario.')
    else:
        form = UsuarioEditForm(instance=usuario)
    
    return render(request, 'Usuarios/editar_usuario.html', {'form': form, 'usuario': usuario})

@login_required
@user_passes_test(es_administrador)
def eliminar_usuario(request, pk):
    """Vista para eliminar un usuario"""
    usuario = get_object_or_404(Usuario, pk=pk)
    
    if request.method == 'POST':
        if usuario.pk == request.user.pk:
            return JsonResponse({'success': False, 'error': 'No puedes eliminar tu propio usuario'})
        
        usuario.delete()
        return JsonResponse({'success': True})
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'})

@login_required
@user_passes_test(es_administrador)
def toggle_estado_usuario(request, pk):
    """Vista para activar/desactivar un usuario"""
    usuario = get_object_or_404(Usuario, pk=pk)
    
    if request.method == 'POST':
        if usuario.pk == request.user.pk:
            return JsonResponse({'success': False, 'error': 'No puedes desactivar tu propio usuario'})
        
        usuario.is_active = not usuario.is_active
        usuario.save()
        estado = 'activado' if usuario.is_active else 'desactivado'
        return JsonResponse({'success': True, 'estado': estado, 'is_active': usuario.is_active})
    
    return JsonResponse({'success': False, 'error': 'Método no permitido'})