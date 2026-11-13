import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('app_usuarios', '0002_codigoverificacion'),
    ]

    operations = [
        migrations.AlterField(
            model_name='codigoverificacion',
            name='usuario',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='codigos_verificacion',
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AddField(
            model_name='codigoverificacion',
            name='canal',
            field=models.CharField(
                choices=[('correo', 'Correo electrónico'), ('sms', 'SMS al teléfono')],
                default='correo',
                max_length=10,
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='codigoverificacion',
            name='verificado',
            field=models.BooleanField(default=False),
        ),
        migrations.AddConstraint(
            model_name='codigoverificacion',
            constraint=models.UniqueConstraint(fields=('usuario', 'canal'), name='un_codigo_por_canal'),
        ),
    ]
