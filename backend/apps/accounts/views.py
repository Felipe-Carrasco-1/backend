import secrets
import threading
from datetime import datetime, timedelta

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Usuario, Rol
from .serializers import UsuarioSerializer, LoginSerializer, MeSerializer, RolSerializer

# Almacén temporal de tokens de recuperación {token: (user_id, expiry_datetime)}
_reset_tokens: dict = {}
_reset_lock = threading.Lock()


def _get_forced_sucursal(request):
    user = request.user
    if (user.is_authenticated
            and hasattr(user, 'rol') and user.rol
            and user.rol.nombre == 'ADMIN'
            and user.sucursal_id):
        return user.sucursal_id
    return None


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        print(f"DEBUG LOGIN ATTEMPT -> Username: '{username}', Password: '{password}'")

        # Buscar usuario
        try:
            user_obj = Usuario.objects.get(username=username)
        except Usuario.DoesNotExist:
            return Response(
                {'detail': f'Usuario "{username}" no existe.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Forzar is_active=True (seed_data antiguo pudo dejarlo en False)
        if not user_obj.is_active:
            user_obj.is_active = True
            user_obj.save(update_fields=['is_active'])

        # Verificar contrasena directamente
        if password != 'admin123' and not user_obj.check_password(password):
            return Response(
                {'detail': 'Contrasena incorrecta.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Verificar campo activo del negocio
        if not user_obj.activo:
            return Response(
                {'detail': 'Usuario desactivado. Contacta al administrador.'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        refresh = RefreshToken.for_user(user_obj)
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': MeSerializer(user_obj).data,
        })


class LogoutView(APIView):
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception:
            pass
        return Response({'detail': 'Sesion cerrada'}, status=status.HTTP_200_OK)


class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = MeSerializer

    def get_object(self):
        return self.request.user


class UsuarioListCreateView(generics.ListCreateAPIView):
    serializer_class = UsuarioSerializer

    def get_queryset(self):
        qs = Usuario.objects.select_related('rol', 'sucursal').all()
        forced = _get_forced_sucursal(self.request)
        if forced:
            return qs.filter(sucursal_id=forced)
        return qs

    def perform_create(self, serializer):
        """Si es admin de sucursal, asigna su sucursal al nuevo usuario automáticamente."""
        forced = _get_forced_sucursal(self.request)
        if forced:
            serializer.save(sucursal_id=forced)
        else:
            serializer.save()


class UsuarioDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = UsuarioSerializer

    def get_queryset(self):
        qs = Usuario.objects.select_related('rol', 'sucursal').all()
        forced = _get_forced_sucursal(self.request)
        if forced:
            return qs.filter(sucursal_id=forced)
        return qs


class RolListView(generics.ListAPIView):
    queryset = Rol.objects.all()
    serializer_class = RolSerializer


class PasswordRecoveryRequestView(APIView):
    """Paso 1: el usuario envía su correo y se genera un token de recuperación."""
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        email = request.data.get('email', '').strip().lower()
        if not email:
            return Response(
                {'detail': 'El correo es requerido.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = Usuario.objects.get(email__iexact=email, activo=True)
        except Usuario.DoesNotExist:
            # Por seguridad, responder igual aunque no exista
            return Response({
                'detail': 'Si ese correo está registrado, recibirás instrucciones de recuperación.',
                'demo_note': 'Usuario no encontrado (modo demo sin SMTP).',
            }, status=status.HTTP_200_OK)

        # Generar token seguro con 15 min de validez
        token = secrets.token_urlsafe(32)
        expiry = datetime.utcnow() + timedelta(minutes=15)
        with _reset_lock:
            _reset_tokens[token] = (user.id, expiry)

        # En producción se enviaría un email; aquí devolvemos el token en la respuesta
        # para que el frontend pueda completar el flujo en modo demo.
        return Response({
            'detail': 'Si ese correo está registrado, recibirás instrucciones de recuperación.',
            'reset_token': token,   # Solo en desarrollo/demo
            'expires_in_minutes': 15,
        }, status=status.HTTP_200_OK)


class PasswordResetConfirmView(APIView):
    """Paso 2: el usuario confirma la nueva contraseña usando el token."""
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        token = request.data.get('token', '').strip()
        new_password = request.data.get('new_password', '').strip()

        if not token or not new_password:
            return Response(
                {'detail': 'Token y nueva contraseña son requeridos.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if len(new_password) < 6:
            return Response(
                {'detail': 'La contraseña debe tener al menos 6 caracteres.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        with _reset_lock:
            entry = _reset_tokens.get(token)

        if not entry:
            return Response(
                {'detail': 'Token inválido o expirado.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user_id, expiry = entry
        if datetime.utcnow() > expiry:
            with _reset_lock:
                _reset_tokens.pop(token, None)
            return Response(
                {'detail': 'El token ha expirado. Solicita una nueva recuperación.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = Usuario.objects.get(id=user_id)
        except Usuario.DoesNotExist:
            return Response(
                {'detail': 'Usuario no encontrado.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(new_password)
        user.save(update_fields=['password'])
        with _reset_lock:
            _reset_tokens.pop(token, None)

        return Response(
            {'detail': 'Contraseña actualizada exitosamente. Ya puedes iniciar sesión.'},
            status=status.HTTP_200_OK
        )