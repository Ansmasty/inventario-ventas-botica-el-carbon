from django.shortcuts import render
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User, Group
from django.contrib import messages
# Importar el modelo Usuario personalizado
from .models import Usuario  # Añade esta línea para importar tu modelo personalizado

# Create your views here.
def login_view(request):
    error = None
    mensaje = None
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('inventario:dashboard') # Cambia 'home' por la vista principal de tu sistema
        else:
            error = "Usuario o contraseña incorrectos."
    return render(request, "Usuarios/login.html", {"error": error, "mensaje": mensaje})


def logout_view(request):
    logout(request)
    return redirect('login')


def admin_usuarios(request):
    if request.method == "POST":
        if 'username' in request.POST:  # Crear usuario
            username = request.POST.get('username')
            email = request.POST.get('email')
            password = request.POST.get('password')
            rol = request.POST.get('rol', 'vendedor')  # Valor por defecto: vendedor
            group_id = request.POST.get('user_group')
            
            if username and email and password:
                try:
                    # Crear usuario usando nuestro modelo personalizado Usuario
                    user = Usuario.objects.create_user(
                        username=username, 
                        email=email, 
                        password=password
                    )
                    
                    # Asignar rol
                    user.rol = rol
                    user.save()
                    
                    # Asignar grupo si se seleccionó uno
                    if group_id:
                        try:
                            group = Group.objects.get(id=group_id)
                            user.groups.add(group)
                        except Group.DoesNotExist:
                            messages.warning(request, f"El grupo seleccionado no existe.")
                    
                    messages.success(request, f"Usuario {username} creado exitosamente con rol: {user.get_rol_display()}.")
                except Exception as e:
                    messages.error(request, f"Error al crear el usuario: {str(e)}")
            else:
                messages.error(request, "Todos los campos son obligatorios.")
                
        elif 'group_name' in request.POST:  # Crear grupo
            group_name = request.POST.get('group_name')
            if group_name:
                try:
                    Group.objects.create(name=group_name)
                    messages.success(request, f"Grupo '{group_name}' creado exitosamente.")
                except Exception as e:
                    messages.error(request, f"Error al crear el grupo: {str(e)}")
            else:
                messages.error(request, "El nombre del grupo es obligatorio.")
    
    # Obtener todos los usuarios y grupos para mostrarlos en la vista (solo una vez)
    users = Usuario.objects.all().order_by('username')
    groups = Group.objects.all().order_by('name')
    
    return render(request, 'Usuarios/admin_usuarios.html', {
        'users': users,
        'groups': groups
    })