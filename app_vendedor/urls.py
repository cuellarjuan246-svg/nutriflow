from django.urls import path
from . import views


app_name = 'app_vendedor'


urlpatterns = [
    path('', views.punto_de_venta, name='punto_de_venta'),
    path('cliente/', views.seleccionar_cliente, name='seleccionar_cliente'),
    path('finalizar/', views.finalizar_venta, name='finalizar_venta'),
]
