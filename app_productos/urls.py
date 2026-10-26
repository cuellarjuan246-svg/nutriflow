from django.urls import path
from . import views


app_name = 'app_productos'


urlpatterns = [
    path('', views.catalogo, name='catalogo'),
    path('<int:pk>/', views.detalle, name='detalle'),
    path('admin/lista/', views.lista_admin, name='lista_admin'),
    path('admin/nuevo/', views.guardar, name='agregar'),
    path('admin/<int:pk>/editar/', views.guardar, name='editar'),
    path('admin/<int:pk>/estado/', views.activar_desactivar, name='activar_desactivar'),
    path('admin/<int:pk>/eliminar/', views.eliminar, name='eliminar'),
]
