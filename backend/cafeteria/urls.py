from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from apps.accounts.views import LoginView, LogoutView, MeView, PasswordRecoveryRequestView, PasswordResetConfirmView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/login/', LoginView.as_view(), name='login'),
    path('api/auth/logout/', LogoutView.as_view(), name='logout'),
    path('api/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/auth/me/', MeView.as_view(), name='me'),
    path('api/auth/recuperar-password/', PasswordRecoveryRequestView.as_view(), name='password-recovery'),
    path('api/auth/reset-password/', PasswordResetConfirmView.as_view(), name='password-reset'),
    path('api/sucursales/', include('apps.sucursales.urls')),
    path('api/productos/', include('apps.productos.urls')),
    path('api/inventario/', include('apps.inventario.urls')),
    path('api/ventas/', include('apps.ventas.urls')),
    path('api/caja/', include('apps.caja.urls')),
    path('api/reportes/', include('apps.reportes.urls')),
    path('api/usuarios/', include('apps.accounts.urls')),
    path('api/clientes/', include('apps.clientes.urls')),
]
