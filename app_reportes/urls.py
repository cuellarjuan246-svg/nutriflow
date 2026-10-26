from django.urls import path
from . import views


app_name = 'app_reportes'


urlpatterns = [
    path('', views.ver, name='ver'),
    path('exportar/', views.exportar, name='exportar'),
]
