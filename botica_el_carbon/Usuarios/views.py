from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from rest_framework import status, viewsets, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import action
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Usuario
from .serializers import (
    UsuarioSerializer, UsuarioCreateSerializer, 
    ChangePasswordSerializer, LoginSerializer, GroupSerializer
)
from .permissions import (
    IsAdministrator, IsManager, IsStaff, IsAdminOrManager, 
    IsAdminOrManagerOrStaff, IsOwnerOrAdmin
)
from django.contrib.auth.models import Group
from .groups import create_default_groups

# Vista tradicional para login web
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
# Vistas API para autenticación
class LoginAPIView(APIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = LoginSerializer
    
    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        
        user = authenticate(username=username, password=password)
        
        if user is None:
            return Response(
                {"error": "Credenciales inválidas"}, 
                status=status.HTTP_401_UNAUTHORIZED
            )
            
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'rol': user.rol
            }
        })

class LogoutAPIView(APIView):
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"message": "Sesión cerrada correctamente"}, status=status.HTTP_200_OK)
        except Exception:
            return Response({"error": "Error al cerrar sesión"}, status=status.HTTP_400_BAD_REQUEST)

class UsuarioViewSet(viewsets.ModelViewSet):
    queryset = Usuario.objects.all()
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UsuarioCreateSerializer
        return UsuarioSerializer
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdministrator() | IsManager()]
        else:
            return [IsAdminOrManagerOrStaff()]
    
    @action(detail=True, methods=['post'], permission_classes=[IsOwnerOrAdmin])
    def change_password(self, request, pk=None):
        user = self.get_object()
        serializer = ChangePasswordSerializer(data=request.data)
        
        if serializer.is_valid():
            if not user.check_password(serializer.data.get('old_password')):
                return Response({'error': 'Contraseña actual incorrecta'}, 
                               status=status.HTTP_400_BAD_REQUEST)
            
            user.set_password(serializer.data.get('new_password'))
            user.save()
            
            return Response({'message': 'Contraseña actualizada correctamente'}, 
                          status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], permission_classes=[IsAdministrator])
    def setup_groups(self, request):
        """Endpoint para inicializar grupos y permisos predeterminados"""
        try:
            create_default_groups()
            return Response({
                'status': 'success',
                'message': 'Grupos y permisos configurados correctamente'
            })
        except Exception as e:
            return Response({
                'status': 'error',
                'message': f'Error al configurar grupos y permisos: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Añadir un ViewSet para manejar grupos
class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    permission_classes = [IsAdministrator]

def logout_view(request):
    logout(request)
    return redirect('login')
