# Autenticación REST v1

Los tokens se emiten con Simple JWT. El access dura cinco minutos y el refresh siete días desde cada emisión o rotación. El refresh anterior queda en la lista de revocados bajo un bloqueo PostgreSQL sobre el registro emitido. Una segunda rotación con el mismo token falla. El cierre conserva la idempotencia durante la vida del refresh y el access vigente vence por separado.

Configura JWT_SIGNING_KEY con una clave aleatoria de al menos 32 bytes en el gestor de secretos. El servicio usa SECRET_KEY del entorno como respaldo. Cuando ambas variables faltan, genera una clave efímera para ese proceso. Define la misma clave en todos los procesos que emitan o validen tokens. Cambiarla invalida los JWT previos. Las tablas de Simple JWT se preparan con las migraciones incluidas en la dependencia. El comando flushexpiredtokens limpia tokens expirados de esas tablas.

El canje institucional exige una sesión del flujo allauth, correo verificado y la afirmación de Google Workspace para GOOGLE_INSTITUTIONAL_DOMAIN, cuyo valor inicial es unsa.edu.pe. El canje comprueba el CSRF de Django. La procedencia se elimina al iniciar otra sesión local o demo y la allowlist determina el rol administrativo cuando se atiende cada petición. Los tokens se entregan en el cuerpo JSON con política de caché privada y sin almacenamiento.
