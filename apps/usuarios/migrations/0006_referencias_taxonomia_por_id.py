"""Conserva carrera_id y la tabla de preferencias, incluidas sus FK físicas."""

from django.db import migrations, models
from django.db.models import deletion


class Migration(migrations.Migration):
    dependencies = [("usuarios", "0005_alter_perfiltalento_dni")]

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.RemoveField("perfiltalento", "carrera"),
                migrations.RemoveField("perfiltalento", "carreras_extra"),
                migrations.AddField(
                    "perfiltalento", "carrera_id",
                    models.BigIntegerField("carrera", null=True, blank=True, db_index=True),
                ),
                migrations.CreateModel(
                    name="CarreraExtra",
                    fields=[
                        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                        ("carrera_id", models.BigIntegerField(db_index=True)),
                        ("perfil", models.ForeignKey(db_column="perfiltalento_id", on_delete=deletion.CASCADE,
                                                    related_name="carreras_extra", to="usuarios.perfiltalento")),
                    ],
                    options={
                        "db_table": "usuarios_perfiltalento_carreras_extra",
                        "unique_together": {("perfil", "carrera_id")},
                    },
                ),
            ],
        ),
    ]
