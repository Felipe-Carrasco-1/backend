from django.urls import path
from .views import SucursalListCreateView, SucursalDetailView

urlpatterns = [
    path('', SucursalListCreateView.as_view(), name='sucursal-list'),
    path('<int:pk>/', SucursalDetailView.as_view(), name='sucursal-detail'),
]
