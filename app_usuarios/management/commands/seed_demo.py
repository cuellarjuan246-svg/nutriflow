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


def _foto(id_unsplash):
    return f'https://images.unsplash.com/photo-{id_unsplash}?w=600&q=80&auto=format&fit=crop'


# Ficha de cada producto de ejemplo, como en las tiendas de nutrición deportiva:
# descripción corta, beneficios (líneas con •), modo de uso e información nutricional.
FICHAS = {
    'Whey Protein Gold Standard': dict(
        imagen=_foto('1693996045300-521e9d08cabc'),
        descripcion=(
            'Proteína de suero de leche (whey) de alta calidad con 24 g de proteína por servicio. '
            'Ideal después de entrenar o para completar tu proteína del día.\n'
            '• Ayuda a ganar y mantener masa muscular\n'
            '• Favorece la recuperación después del entrenamiento\n'
            '• Aporta aminoácidos esenciales y 5,5 g de BCAA por servicio\n'
            '• Fácil de mezclar, baja en grasa y en azúcar'
        ),
        modo_uso='Mezcla 1 scoop (30 g) con 200 a 250 ml de agua o leche. Tómalo después de entrenar o entre comidas.',
        ingredientes=(
            'Por servicio (30 g): 120 kcal · 24 g de proteína · 3 g de carbohidratos · 1,5 g de grasa. '
            'Ingredientes: aislado y concentrado de proteína de suero de leche, cacao, saborizantes, '
            'lecitina de soya y sucralosa. Contiene leche y soya.'
        ),
    ),
    'Creatina Monohidrato': dict(
        imagen=_foto('1693996045435-af7c48b9cafb'),
        descripcion=(
            'Creatina monohidratada micronizada, 100 % pura y sin sabor. Uno de los suplementos más '
            'estudiados para mejorar la fuerza y el rendimiento en ejercicios de alta intensidad.\n'
            '• Aumenta la fuerza y la potencia en series cortas e intensas\n'
            '• Ayuda a ganar masa muscular junto con el entrenamiento\n'
            '• Mejora el rendimiento en esfuerzos repetidos\n'
            '• Se disuelve fácilmente y no tiene sabor'
        ),
        modo_uso='Mezcla 1 cucharadita (5 g) con agua o jugo una vez al día, todos los días, incluso sin entrenar.',
        ingredientes='Por servicio (5 g): 0 kcal · 5 g de creatina monohidratada. Ingredientes: creatina monohidratada micronizada (100 %).',
    ),
    'Pre-Workout Extreme': dict(
        imagen=_foto('1763747958224-7726941b0b15'),
        descripcion=(
            'Fórmula pre-entreno con cafeína, beta-alanina y citrulina para entrenar con más energía, '
            'enfoque y resistencia.\n'
            '• Más energía y concentración durante el entrenamiento\n'
            '• Ayuda a retrasar la fatiga muscular\n'
            '• Favorece la congestión muscular (pump)\n'
            '• Sabor frutal, sin azúcar'
        ),
        modo_uso='Mezcla 1 scoop (10 g) en 250 ml de agua 20 a 30 minutos antes de entrenar. Máximo 1 servicio al día; no lo tomes de noche.',
        ingredientes=(
            'Por servicio (10 g): 15 kcal · 200 mg de cafeína · 3,2 g de beta-alanina · 3 g de L-citrulina · '
            '1,5 g de taurina. Ingredientes: L-citrulina, beta-alanina, taurina, cafeína anhidra, ácido cítrico, '
            'saborizantes y sucralosa. Contiene cafeína: no recomendado para menores de edad, embarazadas ni '
            'personas sensibles a la cafeína.'
        ),
    ),
    'Multivitamínico Premium': dict(
        imagen=_foto('1707129785947-ddc627a8bab9'),
        descripcion=(
            'Complejo de vitaminas y minerales para el día a día, pensado para personas activas que necesitan '
            'cubrir sus requerimientos de micronutrientes.\n'
            '• Apoya el sistema inmune con vitaminas C, D y zinc\n'
            '• Contribuye a la producción de energía con vitaminas del complejo B\n'
            '• Ayuda a la salud de huesos y músculos con calcio, magnesio y vitamina D\n'
            '• Una sola cápsula al día'
        ),
        modo_uso='Toma 1 cápsula al día con el desayuno o con una comida principal.',
        ingredientes=(
            'Por cápsula: vitamina C 90 mg · vitamina D3 1.000 UI · vitamina E 15 mg · complejo B · zinc 11 mg · '
            'magnesio 100 mg · calcio 200 mg · selenio 55 µg. Ingredientes: vitaminas y minerales, gelatina '
            '(cápsula) y celulosa microcristalina.'
        ),
    ),
    'BCAA 2:1:1': dict(
        imagen=_foto('1693996046865-19217d179161'),
        descripcion=(
            'Aminoácidos de cadena ramificada (leucina, isoleucina y valina) en proporción 2:1:1 para apoyar '
            'la recuperación y proteger la masa muscular.\n'
            '• Favorece la recuperación muscular después de entrenar\n'
            '• Ayuda a reducir el dolor muscular\n'
            '• Ayuda a conservar la masa muscular en etapas de definición\n'
            '• Ideal para tomar durante el entrenamiento'
        ),
        modo_uso='Mezcla 1 scoop (7 g) en 300 ml de agua y tómalo antes, durante o después del entrenamiento.',
        ingredientes=(
            'Por servicio (7 g): 20 kcal · 2,5 g de L-leucina · 1,25 g de L-isoleucina · 1,25 g de L-valina. '
            'Ingredientes: L-leucina, L-isoleucina, L-valina, ácido cítrico, saborizantes y sucralosa.'
        ),
    ),
    'Proteína Vegana': dict(
        imagen=_foto('1610970881699-44a5587cabec'),
        descripcion=(
            'Proteína 100 % vegetal a base de arveja y arroz, con 22 g de proteína por servicio. Sin lactosa, '
            'apta para veganos y personas con intolerancia a la lactosa.\n'
            '• Ayuda a ganar y mantener masa muscular\n'
            '• Perfil completo de aminoácidos al combinar arveja y arroz\n'
            '• Sin lactosa, sin gluten y sin soya\n'
            '• De fácil digestión'
        ),
        modo_uso='Mezcla 1 scoop (32 g) con 250 ml de agua, bebida vegetal o en un batido con fruta, después de entrenar o como merienda.',
        ingredientes=(
            'Por servicio (32 g): 125 kcal · 22 g de proteína · 4 g de carbohidratos · 2 g de grasa. '
            'Ingredientes: proteína aislada de arveja, proteína de arroz integral, cacao, goma xantana, '
            'saborizantes naturales y stevia.'
        ),
    ),
    'L-Glutamina': dict(
        imagen=_foto('1704650311140-aba27da8623d'),
        descripcion=(
            'L-glutamina pura en polvo, el aminoácido más abundante en el músculo. Apoya la recuperación '
            'después de entrenamientos exigentes.\n'
            '• Favorece la recuperación muscular\n'
            '• Apoya el sistema inmune en periodos de entrenamiento intenso\n'
            '• Contribuye a la salud intestinal\n'
            '• Sin sabor, se mezcla con cualquier bebida'
        ),
        modo_uso='Mezcla 1 cucharadita (5 g) con agua o con tu batido de proteína, después de entrenar o antes de dormir.',
        ingredientes='Por servicio (5 g): 20 kcal · 5 g de L-glutamina. Ingredientes: L-glutamina (100 %).',
    ),
    'Quemador de Grasa': dict(
        imagen=_foto('1664956618021-73c47736845e'),
        descripcion=(
            'Termogénico en cápsulas con cafeína, té verde y L-carnitina, para complementar una alimentación '
            'balanceada y el ejercicio en etapas de definición.\n'
            '• Apoya el metabolismo de las grasas\n'
            '• Aporta energía para entrenar\n'
            '• Ayuda a controlar el apetito\n'
            '• Complemento para planes de definición'
        ),
        modo_uso='Toma 1 cápsula en la mañana y 1 antes de entrenar. Máximo 2 cápsulas al día; no las tomes después de las 4 p. m.',
        ingredientes=(
            'Por 2 cápsulas: cafeína anhidra 200 mg · extracto de té verde 500 mg · L-carnitina 1.000 mg · '
            'pimienta negra 5 mg. Contiene cafeína: no recomendado para menores de edad, embarazadas ni '
            'personas con hipertensión.'
        ),
    ),
}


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

        # Correo del administrador; si existe la cuenta con el correo anterior, se le cambia.
        correo_admin = os.environ.get('ADMIN_EMAIL', 'admin@nutriflow.com')
        anterior = Usuario.objects.filter(email='admin@supleshop.com', rol='administrador').first()
        if anterior and not Usuario.objects.filter(email=correo_admin).exists():
            anterior.email = anterior.username = correo_admin
            anterior.save(update_fields=['email', 'username'])
            self.stdout.write(self.style.SUCCESS(f'Correo del administrador cambiado a {correo_admin}'))

        if clave_admin and not Usuario.objects.filter(email=correo_admin).exists():
            Administrador.objects.create_user(
                username=correo_admin,
                email=correo_admin,
                password=clave_admin,
                first_name='Carlos Rodríguez',
                telefono='3000000001',
                direccion='Oficina principal',
                is_staff=True,
                is_superuser=True,
            )
            self.stdout.write(self.style.SUCCESS(f'Administrador creado: {correo_admin}'))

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
        actualizados = 0
        for datos in productos_demo:
            categoria = categorias[datos.pop('categoria')]
            descripcion_corta = datos['descripcion']
            ficha = FICHAS.get(datos['nombre'], {})
            producto, creado = Producto.objects.get_or_create(
                nombre=datos['nombre'],
                defaults={**datos, **ficha, 'categoria': categoria}
            )
            # Completa la ficha de los productos de ejemplo que ya existían,
            # sin pisar lo que el administrador haya editado.
            if not creado and ficha:
                cambios = []
                if not producto.imagen:
                    producto.imagen = ficha['imagen']
                    cambios.append('imagen')
                if producto.descripcion == descripcion_corta:
                    producto.descripcion = ficha['descripcion']
                    cambios.append('descripcion')
                for campo in ('modo_uso', 'ingredientes'):
                    if not getattr(producto, campo):
                        setattr(producto, campo, ficha[campo])
                        cambios.append(campo)
                if cambios:
                    producto.save(update_fields=cambios)
                    actualizados += 1
            productos[producto.nombre] = producto

        self.stdout.write(self.style.SUCCESS(
            f'{len(productos)} productos listos ({actualizados} con ficha completada).'
        ))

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
