import os
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from . import views
from django.conf import settings
from django.conf.urls.static import static

# Crear router para viewsets
router = DefaultRouter()
router.register(r'usuarios', views.UsuarioViewSet)
router.register(r'groups', views.GroupViewSet)

urlpatterns = [
    # Vista web tradicional
    path('', views.login_view, name='login'),
    # API endpoints
    path('api/', include(router.urls)),
    path('api/login/', views.LoginAPIView.as_view(), name='api_login'),
    path('api/logout/', views.LogoutAPIView.as_view(), name='api_logout'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('logout/', views.logout_view, name='logout'),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.BASE_DIR / 'static')