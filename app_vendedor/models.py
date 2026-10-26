from django.conf import settings
from django.db import models


class Vendedor(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='vendedor'
    )

    def __str__(self):
        return self.usuario.get_full_name() or self.usuario.username

    def buscar_cliente(self, texto):
        from django.contrib.auth import get_user_model
        from django.db.models import Q

        Usuario = get_user_model()
        return Usuario.objects.filter(rol='cliente').filter(
            Q(first_name__icontains=texto) | Q(email__icontains=texto)
        )
