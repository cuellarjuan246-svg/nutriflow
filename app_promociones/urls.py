from django.urls import path
from . import views


app_name = 'app_promociones'


urlpatterns = [
    path('', views.lista, name='lista'),
    path('nueva/', views.crear, name='crear'),
    path('<int:pk>/estado/', views.activar_desactivar, name='activar_desactivar'),
    path('<int:pk>/eliminar/', views.eliminar, name='eliminar'),
]
