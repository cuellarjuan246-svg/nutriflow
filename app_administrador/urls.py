from django.urls import path
from . import biometria, views


app_name = 'app_administrador'


urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('vendedores/', views.vendedores, name='vendedores'),
    path('venta-rapida/', views.venta_rapida, name='venta_rapida'),
    path('venta-rapida/cobrar/', views.venta_rapida_cobrar, name='venta_rapida_cobrar'),
    path('ayuda/', views.ayuda, name='ayuda'),

    path('biometria/registro/opciones/', biometria.registro_opciones, name='biometria_registro_opciones'),
    path('biometria/registro/verificar/', biometria.registro_verificar, name='biometria_registro_verificar'),
    path('biometria/credencial/<int:pk>/eliminar/', biometria.credencial_eliminar, name='biometria_credencial_eliminar'),
    path('biometria/login/opciones/', biometria.login_opciones, name='biometria_login_opciones'),
    path('biometria/login/verificar/', biometria.login_verificar, name='biometria_login_verificar'),
]
