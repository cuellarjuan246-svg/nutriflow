import datetime
import os

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from app_administrador.models import Administrador
from app_categorias.models import Categoria
from app_clientes.models import Cliente
from app_productos.models import Producto
from app_promociones.models import Promocion
from app_vendedor.models import Vendedor

Usuario = get_user_model()


class Command(BaseCommand):
    help = 'Crea datos de ejemplo: admin, vendedor, cliente, categorías, productos y promociones.'

    def handle(self, *args, **options):
        hoy = timezone.localdate()

        # En el host las contraseñas salen de variables de entorno (no del código público).
        clave_admin = os.environ.get('ADMIN_PASSWORD', 'Admin2024!')
        clave_vendedor = os.environ.get('VENDEDOR_PASSWORD', 'Vendedor123!')
        if not settings.DEBUG and ('ADMIN_PASSWORD' not in os.environ or 'VENDEDOR_PASSWORD' not in os.environ):
            self.stdout.write(self.style.WARNING(
                'Define ADMIN_PASSWORD y VENDEDOR_PASSWORD en el host; no se crean usuarios con claves de ejemplo.'
            ))
            clave_admin = clave_vendedor = None

        if clave_admin and not Usuario.objects.filter(email='admin@supleshop.com').exists():
            Administrador.objects.create_user(
                username='admin@supleshop.com',
                email='admin@supleshop.com',
                password=clave_admin,
                first_name='Carlos Rodríguez',
                telefono='3000000001',
                direccion='Oficina principal',
                is_staff=True,
                is_superuser=True,
            )
            self.stdout.write(self.style.SUCCESS('Administrador creado: admin@supleshop.com'))

        if clave_vendedor and not Usuario.objects.filter(email='maria.gonzalez@supleshop.com').exists():
            Vendedor.objects.create_user(
                username='maria.gonzalez@supleshop.com',
                email='maria.gonzalez@supleshop.com',
                password=clave_vendedor,
                first_name='María González',
                telefono='3000000002',
                direccion='Punto de venta principal',
            )
            self.stdout.write(self.style.SUCCESS('Vendedor creado: maria.gonzalez@supleshop.com'))

        # El cliente de prueba (clave pública) solo existe en desarrollo.
        if settings.DEBUG and not Usuario.objects.filter(email='juan@ejemplo.com').exists():
            Cliente.objects.create_user(
                username='juan@ejemplo.com',
                email='juan@ejemplo.com',
                password='cliente123',
                first_name='Juan Pérez',
                telefono='3000000003',
                direccion='Calle 123 #45-67',
            )
            self.stdout.write(self.style.SUCCESS('Cliente de prueba creado: juan@ejemplo.com / cliente123'))

        categorias = {}
        for nombre, color in [
            ('Proteínas', '#2563eb'),
            ('Creatinas', '#16a34a'),
            ('Pre-Entreno', '#dc2626'),
            ('Vitaminas', '#f59e0b'),
            ('Aminoácidos', '#9333ea'),
        ]:
            categorias[nombre], _ = Categoria.objects.get_or_create(nombre=nombre, defaults={'color': color})

        productos_demo = [
            dict(nombre='Whey Protein Gold Standard', categoria='Proteínas',
                 descripcion='Proteína de suero de alta calidad para desarrollo muscular',
                 objetivo='Ganar masa muscular', precio=89900, stock=45),
            dict(nombre='Creatina Monohidrato', categoria='Creatinas',
                 descripcion='Creatina pura para aumentar fuerza y rendimiento',
                 objetivo='Ganar masa muscular', precio=45000, stock=60),
            dict(nombre='Pre-Workout Extreme', categoria='Pre-Entreno',
                 descripcion='Energía explosiva para tus entrenamientos',
                 objetivo='Aumentar energía', precio=65000, stock=32),
            dict(nombre='Multivitamínico Premium', categoria='Vitaminas',
                 descripcion='Complejo vitamínico completo diario',
                 objetivo='Salud general', precio=52000, stock=78),
            dict(nombre='BCAA 2:1:1', categoria='Aminoácidos',
                 descripcion='Aminoácidos ramificados para recuperación',
                 objetivo='Recuperación', precio=58000, stock=41),
            dict(nombre='Proteína Vegana', categoria='Proteínas',
                 descripcion='Proteína plant-based de guisante y arroz',
                 objetivo='Ganar masa muscular', precio=75000, stock=28),
            dict(nombre='L-Glutamina', categoria='Aminoácidos',
                 descripcion='Recuperación muscular y sistema inmune',
                 objetivo='Recuperación', precio=48000, stock=55),
            dict(nombre='Quemador de Grasa', categoria='Vitaminas',
                 descripcion='Termogénico para definición muscular',
                 objetivo='Perder grasa', precio=82000, stock=0),
        ]

        productos = {}
        for datos in productos_demo:
            categoria = categorias[datos.pop('categoria')]
            producto, _ = Producto.objects.get_or_create(
                nombre=datos['nombre'],
                defaults={**datos, 'categoria': categoria}
            )
            productos[producto.nombre] = producto

        self.stdout.write(self.style.SUCCESS(f'{len(productos)} productos listos.'))

        Promocion.objects.get_or_create(
            producto=productos['Whey Protein Gold Standard'],
            defaults=dict(
                porcentaje_descuento=20,
                fecha_inicio=hoy - datetime.timedelta(days=5),
                fecha_fin=hoy + datetime.timedelta(days=25),
                activa=True,
            )
        )
        Promocion.objects.get_or_create(
            producto=productos['Pre-Workout Extreme'],
            defaults=dict(
                porcentaje_descuento=15,
                fecha_inicio=hoy - datetime.timedelta(days=5),
                fecha_fin=hoy + datetime.timedelta(days=25),
                activa=True,
            )
        )
        Promocion.objects.get_or_create(
            codigo='DESCUENTO10',
            defaults=dict(
                porcentaje_descuento=10,
                fecha_inicio=hoy - datetime.timedelta(days=5),
                fecha_fin=hoy + datetime.timedelta(days=60),
                activa=True,
            )
        )

        self.stdout.write(self.style.SUCCESS('Datos de ejemplo listos.'))
