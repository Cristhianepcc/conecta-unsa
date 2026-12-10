"""Conserva columnas, enlaces, índices y FK de PostgreSQL."""

from django.db import migrations, models
from django.db.models import deletion


class Migration(migrations.Migration):
    dependencies = [("convocatorias", "0003_interaccionconvocatoria")]

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.RemoveField("convocatoria", "empresa"),
                migrations.RemoveField("convocatoria", "carreras_objetivo"),
                migrations.AddField("convocatoria", "empresa_id",
                                    models.BigIntegerField("empresa", db_index=True)),
                migrations.CreateModel(
                    name="CarreraObjetivo",
                    fields=[
                        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                        ("carrera_id", models.BigIntegerField(db_index=True)),
                        ("convocatoria", models.ForeignKey(on_delete=deletion.CASCADE,
                                                           related_name="vinculos_carrera", to="convocatorias.convocatoria")),
                    ],
                    options={
                        "db_table": "convocatorias_convocatoria_carreras_objetivo",
                        "unique_together": {("convocatoria", "carrera_id")},
                    },
                ),
            ],
        ),
    ]
