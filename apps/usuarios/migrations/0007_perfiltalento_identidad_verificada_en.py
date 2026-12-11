from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("usuarios", "0006_referencias_taxonomia_por_id")]

    operations = [
        migrations.AddField(
            model_name="perfiltalento",
            name="identidad_verificada_en",
            field=models.DateTimeField("verificación de identidad", null=True, blank=True),
        ),
    ]
