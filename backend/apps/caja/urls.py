from django.urls import path
from .views import CajaListView, CajaDetailView, AbrirCajaView, CerrarCajaView, CajaActivaView

urlpatterns = [
    path('', CajaListView.as_view(), name='caja-list'),
    path('activa/', CajaActivaView.as_view(), name='caja-activa'),
    path('abrir/', AbrirCajaView.as_view(), name='caja-abrir'),
    path('<int:pk>/', CajaDetailView.as_view(), name='caja-detail'),
    path('<int:pk>/cerrar/', CerrarCajaView.as_view(), name='caja-cerrar'),
]
