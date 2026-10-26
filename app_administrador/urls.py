from django.urls import path
from . import views


app_name = 'app_administrador'


urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('vendedores/', views.vendedores, name='vendedores'),
]
