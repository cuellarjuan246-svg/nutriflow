from django.contrib.auth.models import UserManager
from django.db import models
from django.db.models import Q

from app_usuarios.models import Usuario


class Vendedor(Usuario):
    """Especialización de Usuario (herencia real de Django) para el rol vendedor."""

    objects = UserManager()

    class Meta:
        verbose_name = 'vendedor'
        verbose_name_plural = 'vendedores'

    def save(self, *args, **kwargs):
        self.rol = Usuario.ROL_VENDEDOR
        super().save(*args, **kwargs)

    def buscar_cliente(self, texto):
        return Usuario.objects.filter(rol=Usuario.ROL_CLIENTE).filter(
            Q(first_name__icontains=texto) | Q(email__icontains=texto)
        )
