from django.urls import path
from .views import ProductoListCreateView, ProductoDetailView, CategoriaListCreateView, CategoriaDetailView

urlpatterns = [
    path('', ProductoListCreateView.as_view(), name='producto-list'),
    path('<int:pk>/', ProductoDetailView.as_view(), name='producto-detail'),
    path('categorias/', CategoriaListCreateView.as_view(), name='categoria-list'),
    path('categorias/<int:pk>/', CategoriaDetailView.as_view(), name='categoria-detail'),
]
