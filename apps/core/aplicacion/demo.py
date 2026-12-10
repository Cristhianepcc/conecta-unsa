"""Configuración de la cuenta administrativa fija de demostración."""

from django.conf import settings

from apps.core.models import AdminAllowlist


def correo_admin_demo() -> str:
    if not settings.DEMO_MODE:
        raise PermissionError("Disponible solo en modo demo.")
    correo = "demo.admin@unsa.edu.pe"
    AdminAllowlist.objects.get_or_create(email=correo, defaults={"nota": "Admin demo"})
    return correo
