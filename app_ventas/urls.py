from django.urls import path
from . import views


app_name = 'app_ventas'


urlpatterns = [
    path('historial/', views.historial, name='historial'),
    path('<int:pk>/', views.comprobante, name='comprobante'),
    path('<int:pk>/anular/', views.anular_venta, name='anular'),
]
