from django.urls import path
from . import views


app_name = 'app_carrito'


urlpatterns = [
    path('', views.ver, name='ver'),
    path('agregar/<int:producto_id>/', views.agregar, name='agregar'),
    path('detalle/<int:detalle_id>/cantidad/', views.modificar_cantidad, name='modificar_cantidad'),
    path('detalle/<int:detalle_id>/eliminar/', views.eliminar, name='eliminar'),
    path('cupon/', views.aplicar_cupon, name='aplicar_cupon'),
    path('finalizar/', views.finalizar_compra, name='finalizar_compra'),
]
