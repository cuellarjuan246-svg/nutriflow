from django.urls import path
from . import views


app_name = 'app_usuarios'


urlpatterns = [
    path('', views.Registrar, name='login'),
    path('salir/', views.logout_view, name='logout'),
    path('notificaciones/', views.notificaciones, name='notificaciones'),
    path('notificaciones/<int:pk>/leida/', views.marcar_leida, name='marcar_leida'),
]
