"""Reutiliza la tabla M2M y mantiene la eliminación de vínculos al borrar su destino."""

from django.db import migrations, models
from django.db.models import deletion


def _cambiar_borrado(schema_editor, accion):
    conexion = schema_editor.connection
    if conexion.vendor != "postgresql":
        return
    tabla = "notificaciones_resumensemanallog_convocatorias"
    destino = "convocatorias_convocatoria"
    with conexion.cursor() as cursor:
        cursor.execute(
            """
            SELECT conname FROM pg_constraint
            WHERE contype = 'f' AND conrelid = %s::regclass AND confrelid = %s::regclass
            """,
            [tabla, destino],
        )
        [(restriccion,)] = cursor.fetchall()
    citar = schema_editor.quote_name
    schema_editor.execute(f"ALTER TABLE {citar(tabla)} DROP CONSTRAINT {citar(restriccion)}")
    schema_editor.execute(
        f"ALTER TABLE {citar(tabla)} ADD CONSTRAINT {citar(restriccion)} "
        f"FOREIGN KEY (convocatoria_id) REFERENCES {citar(destino)} (id) "
        f"ON DELETE {accion} DEFERRABLE INITIALLY DEFERRED"
    )


def _eliminacion_por_bd(apps, schema_editor):
    _cambiar_borrado(schema_editor, "CASCADE")


def _eliminacion_por_orm(apps, schema_editor):
    _cambiar_borrado(schema_editor, "NO ACTION")


class Migration(migrations.Migration):
    dependencies = [
        ("convocatorias", "0004_referencias_empresa_y_carreras"),
        ("notificaciones", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(_eliminacion_por_bd, _eliminacion_por_orm),
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.RemoveField("resumensemanallog", "convocatorias"),
                migrations.CreateModel(
                    name="ConvocatoriaEnviada",
                    fields=[
                        ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                        ("convocatoria_id", models.BigIntegerField(db_index=True)),
                        ("resumen", models.ForeignKey(
                            to="notificaciones.resumensemanallog", on_delete=deletion.CASCADE,
                            db_column="resumensemanallog_id", related_name="envios",
                        )),
                    ],
                    options={
                        "db_table": "notificaciones_resumensemanallog_convocatorias",
                        "unique_together": {("resumen", "convocatoria_id")},
                    },
                ),
            ],
        ),
    ]
