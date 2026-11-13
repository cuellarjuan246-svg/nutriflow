from django.urls import path
from . import views


app_name = 'app_clientes'


urlpatterns = [
    path('registro/', views.registro, name='registro'),
    path('verificar/', views.verificar, name='verificar'),
    path('perfil/', views.perfil, name='perfil'),
    path('calificar/<int:producto_id>/', views.calificar, name='calificar'),
]
