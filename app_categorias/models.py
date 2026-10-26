from django.db import models


class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    color = models.CharField(max_length=20, default='#030213')

    class Meta:
        ordering = ['nombre']
        verbose_name_plural = 'categorías'

    def __str__(self):
        return self.nombre
