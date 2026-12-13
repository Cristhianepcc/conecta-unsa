"""Metadatos y tipos de OpenAPI para las operaciones montadas en DRF."""

from dataclasses import dataclass

from drf_spectacular.openapi import AutoSchema
from drf_spectacular.utils import OpenApiRequest, OpenApiResponse

from . import autenticacion, catalogos, convocatorias, core, matching, notificaciones, usuarios


APPLICATION_JSON = "application/json"
TEXTO = {"type": "string"}
ENTERO = {"type": "integer"}
ID = {"type": "integer", "minimum": 1}
BOOLEANO = {"type": "boolean"}
FECHA = {"type": "string", "format": "date"}
INSTANTE = {"type": "string", "format": "date-time"}
MONTO = {"type": "string", "pattern": r"^-?[0-9]+(\.[0-9]{2})?$"}


def _campos_texto(nombres):
    return {nombre: TEXTO.copy() for nombre in nombres}


def objeto(**propiedades):
    return {"type": "object", "properties": propiedades, "required": list(propiedades)}


def arreglo(items):
    return {"type": "array", "items": items}


def referencia(nombre):
    return {"$ref": f"#/components/schemas/{nombre}"}


def nulo(esquema):
    if "$ref" in esquema:
        return {"type": "object", "nullable": True, "allOf": [esquema]}
    return {**esquema, "nullable": True}


def opciones(*valores):
    return {"type": "string", "enum": list(valores)}


EMPRESA_PUBLICA = objeto(id=ID, nombre=TEXTO, verificada=BOOLEANO, logo_src=TEXTO,
                         banner_src=TEXTO, es_referencial=BOOLEANO)
BANDAS = {
    "banda_salarial_min": nulo(MONTO),
    "banda_salarial_max": nulo(MONTO),
}
RESUMEN = objeto(
    id=ID, titulo=TEXTO, tipo=TEXTO, empresa=EMPRESA_PUBLICA,
    estado=TEXTO, modalidad=TEXTO, ubicacion=TEXTO, fecha_limite=nulo(FECHA),
    transparencia_pct=ENTERO, etiqueta_transparencia=TEXTO,
    creada_en=INSTANTE, fecha_publicacion=nulo(INSTANTE), dias_para_cierre=nulo(ENTERO),
    cierra_pronto=BOOLEANO, salario_confidencial=BOOLEANO, **BANDAS,
)
AFINIDAD = {"guardada": BOOLEANO, "match": ENTERO, "motivos": arreglo(TEXTO), "chips": arreglo(TEXTO)}
CRITERIO_TRANSPARENCIA = objeto(criterio=TEXTO, etiqueta=TEXTO, puntos=ENTERO, presente=BOOLEANO)

CAMPOS_CONVOCATORIA = {
    "descripcion": TEXTO, "duracion_estimada": TEXTO, "no_discriminacion": BOOLEANO,
    "subvencion_remuneracion": nulo(MONTO), "jornada_horas": nulo(ENTERO),
    "requiere_convenio": nulo(BOOLEANO), "ciclo_minimo": nulo(ENTERO), "tiempo_egreso_meses": nulo(ENTERO),
    "regimen": TEXTO, "bases_url": TEXTO, "cronograma": TEXTO, "entidad_otorgante": TEXTO,
    "no_vinculo": BOOLEANO, "incluye_seguro": nulo(BOOLEANO),
    "vacantes": nulo(ENTERO), "beneficios": TEXTO,
    "discapacidad": BOOLEANO, "carreras_objetivo": arreglo(ID),
}
GESTION = dict(**RESUMEN["properties"], **CAMPOS_CONVOCATORIA, creada_por=TEXTO,
               comentario_revision=TEXTO, medio_postulacion=TEXTO, email_contacto=TEXTO)
EMPRESA_EDITABLE = _campos_texto((
        "razon_social", "nombre_comercial", "tipo", "ciiu", "telefono", "direccion", "web", "linkedin",
        "video_url", "descripcion",
    ))
EMPRESA_ALTA = {"type": "object", "properties": {"ruc": TEXTO, **EMPRESA_EDITABLE}, "required": ["ruc", "razon_social"]}
EMPRESA_CAMBIOS = {
    "type": "object", "properties": {**EMPRESA_EDITABLE,
                                   "logo_img": {"type": "string", "nullable": True, "enum": [None]},
                                   "banner_img": {"type": "string", "nullable": True, "enum": [None]}},
}
RECLUTADOR_ALTA = {
    "type": "object",
    "properties": _campos_texto((
        "username", "password1", "password2", "nombres", "ap_paterno", "dni", "ap_materno", "cargo", "email", "telefono",
    )),
    "required": ["username", "password1", "password2", "nombres", "ap_paterno"],
}


def multipart(partes=()):
    campos = {
        campo: {"type": "string", "description": "Objeto codificado como JSON."}
        for campo in partes
    }
    campos.update(logo_img={"type": "string", "format": "binary"},
                  banner_img={"type": "string", "format": "binary"})
    return {"type": "object", "properties": campos}


DATOS_REVISION = {
    "alertas": arreglo(opciones("duplicado", "incompleta", "baja_transparencia", "exceso_difusion")),
    "duplicados": arreglo(objeto(convocatoria_id=ID, similitud={"type": "number"})),
}
CONTADOR_DELTA = objeto(total=ENTERO, delta=nulo(ENTERO))
COMPONENTES = {
    "Error": objeto(error={
        **objeto(codigo=TEXTO, mensaje=TEXTO),
        "properties": {
            "codigo": TEXTO, "mensaje": TEXTO,
            "campos": {"type": "object", "additionalProperties": arreglo(TEXTO)},
        },
    }),
    "Cuenta": objeto(id=ID, nombre_visible=TEXTO, rol=opciones("egresado", "reclutador", "admin"), perfil_completo=BOOLEANO,
                     destino=opciones("completar-perfil", "dashboard-egresado", "dashboard-empresa", "panel-admin")),
    "Tokens": objeto(access=TEXTO, refresh=TEXTO, cuenta=referencia("Cuenta")),
    "Visibilidad": objeto(activa=BOOLEANO, slug=nulo(TEXTO)),
    "Credencial": objeto(id=ID, tipo=TEXTO, detalle=TEXTO, fuente=TEXTO, visible_para_empresas=BOOLEANO),
    "Perfil": objeto(
        carrera_id=nulo(ID), estado_academico=nulo(TEXTO), identidad_verificada=BOOLEANO, carreras_extra=arreglo(ID),
        tipos_preferidos=arreglo(TEXTO), categorias_silenciadas=arreglo(TEXTO), frecuencia=TEXTO,
        completitud=objeto(pct=ENTERO, hechos=ENTERO, total=ENTERO, items=arreglo(objeto(label=TEXTO, done=BOOLEANO))),
        credenciales=arreglo(referencia("Credencial")), credencial_publica=referencia("Visibilidad"),
    ),
    "CredencialPublica": objeto(
        slug=TEXTO, nombre=TEXTO, carrera=nulo(TEXTO), estado_academico=nulo(TEXTO),
        actualizado_en=INSTANTE, codigo=TEXTO, emitida_en=FECHA, identidad_verificada=BOOLEANO,
        verificada_en={**nulo(FECHA), "description": "Fecha del cotejo con el padrón, si quedó registrada."},
        credenciales=arreglo(objeto(tipo=TEXTO, detalle=TEXTO, fuente=TEXTO, anio=ENTERO)),
    ),
    "Empresa": objeto(
        **EMPRESA_EDITABLE, id=ID, ruc=TEXTO, logo_src=TEXTO, banner_src=TEXTO,
        estado=TEXTO, verificada=BOOLEANO, puede_publicar=BOOLEANO,
    ),
    "ConvResumen": RESUMEN,
    "ConvAfinidad": objeto(**RESUMEN["properties"], **AFINIDAD),
    "ConvPanel": objeto(**RESUMEN["properties"], comentario_revision=TEXTO,
                        desglose_transparencia=arreglo(CRITERIO_TRANSPARENCIA)),
    "ConvGestion": objeto(**GESTION),
    "ConvRevision": objeto(**(GESTION | {"empresa": objeto(
        **EMPRESA_PUBLICA["properties"], ruc=TEXTO, razon_social=TEXTO, estado=TEXTO, estado_nombre=TEXTO,
        web=TEXTO, linkedin=TEXTO,
    )})),
    "ConvDetalle": objeto(**RESUMEN["properties"], **CAMPOS_CONVOCATORIA,
                          activa=BOOLEANO, medio_disponible=BOOLEANO, medio_es_correo=BOOLEANO, **AFINIDAD),
    "TransparenciaBorrador": objeto(
        transparencia_pct=ENTERO, etiqueta_transparencia=TEXTO, desglose_transparencia=arreglo(CRITERIO_TRANSPARENCIA),
        faltantes={**arreglo(TEXTO), "description": "Campos de Nivel 1 y decisión salarial pendientes en el editor."},
    ),
    "Aviso": objeto(id=ID, tipo=TEXTO, mensaje=TEXTO, url=TEXTO, leido=BOOLEANO, creado_en=INSTANTE),
    "Catalogo": objeto(
        areas=arreglo(objeto(id=ID, nombre=TEXTO, orden=ENTERO)),
        facultades=arreglo(objeto(id=ID, area_id=ID, nombre=TEXTO)),
        carreras=arreglo(objeto(id=ID, facultad_id=ID, nombre=TEXTO)),
        grupos_afines=arreglo(objeto(id=ID, nombre=TEXTO, carrera_ids=arreglo(ID))),
    ),
    "DashboardEmpresa": objeto(
        empresa=referencia("Empresa"),
        completitud=objeto(pct=ENTERO, completos=ENTERO, total=ENTERO, items=arreglo(objeto(label=TEXTO, ok=BOOLEANO))),
        metricas=nulo(objeto(activas=ENTERO, publicadas=ENTERO, total=ENTERO, alcance=ENTERO,
                             vistas=CONTADOR_DELTA, guardadas=CONTADOR_DELTA)),
        convocatorias=arreglo(referencia("ConvPanel")), conteos={"type": "object", "additionalProperties": ENTERO},
        atencion=nulo(objeto(observadas=ENTERO, por_vencer=ENTERO, obs_unica_id=nulo(ID))),
        transparencia_resumen=nulo(objeto(promedio=ENTERO, total=ENTERO, criterios=arreglo(
            objeto(criterio=TEXTO, etiqueta=TEXTO, puntos=ENTERO, cumplen=ENTERO, falta=ENTERO, total=ENTERO),
        ))),
    ),
    "Portada": objeto(
        demo_habilitada=BOOLEANO,
        metricas=objeto(convocatorias_activas=ENTERO, carreras_cubiertas=ENTERO, indice_transparencia=ENTERO,
                        empresas_participantes=ENTERO, vistas=ENTERO),
        categorias=arreglo(objeto(label=TEXTO, icono=TEXTO, conteo=ENTERO)),
        destacadas=arreglo(referencia("ConvResumen")),
        resumen=objeto(desde=FECHA, hasta=FECHA, nuevas=ENTERO, empresas=ENTERO, areas=ENTERO, vistas=ENTERO),
    ),
}
for nombre in ("ConvResumen", "ConvAfinidad", "ConvPanel", "ConvDetalle"):
    for campo in BANDAS:
        COMPONENTES[nombre]["required"].remove(campo)


@dataclass(frozen=True)
class Operacion:
    codigo: str
    titulo: str
    respuesta: dict | None
    rol: str
    exito: int
    errores: tuple[int, ...]
    entrada: object = None
    query: object = None
    ejemplo: dict | None = None


OPERACIONES = {}


def registrar(ruta, metodo, codigo, titulo, respuesta, *, rol="autenticado", exito=200,
              errores=(), entrada=None, query=None, ejemplo=None):
    if rol in ("egresado", "reclutador", "admin", "sesion"):
        seguridad = (401, 403)
    elif rol == "autenticado":
        seguridad = (401,)
    else:
        seguridad = ()
    OPERACIONES[(f"/api/v1/{ruta}", metodo)] = Operacion(
        codigo, titulo, referencia(respuesta) if isinstance(respuesta, str) else respuesta,
        rol, exito, tuple(sorted({*errores, *seguridad})), entrada, query, ejemplo,
    )


registrar("auth/empresa/", "POST", "AUTH-01", "Autenticar una empresa", "Tokens", rol="publica",
          entrada=autenticacion.CredencialesEmpresa, errores=(400, 401, 403),
          ejemplo={"username": "empresa_demo", "password": "<contraseña>"})
registrar("auth/institucional/", "POST", "AUTH-02", "Canjear una sesión Google Workspace verificada", "Tokens",
          rol="sesion", errores=(400,))
registrar("auth/refresh/", "POST", "AUTH-03", "Rotar el refresh token", objeto(access=TEXTO, refresh=TEXTO),
          rol="publica", entrada=autenticacion.PeticionRefresh, errores=(400, 401), ejemplo={"refresh": "<refresh>"})
registrar("auth/logout/", "POST", "AUTH-04", "Revocar el refresh token", None, rol="publica", exito=204,
          entrada=autenticacion.PeticionRefresh, errores=(400, 401))
registrar("auth/demo/", "POST", "AUTH-05", "Autenticar una cuenta sintética en desarrollo", "Tokens", rol="publica",
          entrada=autenticacion.CredencialesDemo, errores=(400, 401, 404),
          ejemplo={"rol": "egresado", "password": "<contraseña de demostración>"})
registrar("usuarios/me/", "GET", "USR-01", "Leer la identidad autenticada", "Cuenta")
registrar("usuarios/me/perfil/", "GET", "USR-02", "Leer el perfil de talento", "Perfil", rol="egresado")
registrar("usuarios/me/perfil/", "PUT", "USR-03", "Completar el perfil y otorgar consentimiento", "Perfil",
          rol="egresado", entrada=usuarios.AltaPerfil, errores=(400, 409),
          ejemplo={"carrera_id": 1, "estado_academico": "egresado", "consentimiento_datos": True,
                   "consentimiento_matching": True})
registrar("usuarios/me/preferencias/", "PATCH", "USR-04", "Editar preferencias propias", "Perfil",
          rol="egresado", entrada=usuarios.Preferencias(partial=True), errores=(400,))
registrar("usuarios/me/credenciales/", "POST", "USR-05", "Agregar una credencial autodeclarada", "Credencial",
          rol="egresado", exito=201, entrada=usuarios.AltaCredencial, errores=(400,))
registrar("usuarios/me/credenciales/{id}/", "DELETE", "USR-06", "Eliminar una credencial autodeclarada propia", None,
          rol="egresado", exito=204, errores=(404,))
registrar("usuarios/me/credencial-publica/", "PUT", "USR-07", "Activar o revocar la credencial pública", "Visibilidad",
          rol="egresado", entrada=usuarios.Visibilidad, errores=(400,))
registrar("usuarios/credenciales-publicas/{slug}/", "GET", "USR-08", "Leer una credencial pública activa",
          "CredencialPublica", rol="publica", errores=(404,))
registrar("empresas/", "POST", "EMP-01", "Registrar empresa y cuenta de reclutador", "Empresa",
          rol="publica", exito=201, errores=(400,), entrada={
              APPLICATION_JSON: objeto(empresa=EMPRESA_ALTA, reclutador=RECLUTADOR_ALTA),
              "multipart/form-data": OpenApiRequest({**multipart(("empresa", "reclutador")),
                                                     "required": ["empresa", "reclutador"]}),
          })
registrar("empresas/me/", "GET", "EMP-02", "Leer la empresa vinculada", "Empresa", rol="reclutador", errores=(404,))
registrar("empresas/me/", "PATCH", "EMP-03", "Editar la empresa vinculada y sus imágenes", "Empresa",
          rol="reclutador", errores=(400, 404), entrada={
              APPLICATION_JSON: EMPRESA_CAMBIOS, "multipart/form-data": OpenApiRequest(multipart(("empresa",))),
          })
registrar("empresas/me/dashboard/", "GET", "EMP-04", "Consultar métricas de la empresa", "DashboardEmpresa",
          rol="reclutador", errores=(404,))
registrar("convocatorias/{id}/", "GET", "CON-01", "Leer una convocatoria visible", "ConvDetalle", errores=(404,))
registrar("convocatorias/", "POST", "CON-02", "Enviar una convocatoria válida", "ConvGestion",
          rol="reclutador", exito=201, entrada=convocatorias.EscrituraConvocatoria, errores=(400,))
registrar("convocatorias/{id}/", "PATCH", "CON-03", "Corregir y reenviar una convocatoria propia", "ConvGestion",
          rol="reclutador", entrada=convocatorias.EscrituraConvocatoria(partial=True), errores=(400, 404, 409))
registrar("convocatorias/{id}/postulacion/", "POST", "CON-04", "Obtener el medio de postulación externo",
          objeto(destino=TEXTO), errores=(404, 409))
registrar("convocatorias/{id}/guardado/", "PUT", "CON-05", "Fijar el estado de guardado",
          objeto(convocatoria_id=ID, guardada=BOOLEANO), rol="egresado", entrada=convocatorias.EstadoGuardado,
          errores=(400, 404), ejemplo={"guardada": True})
registrar("convocatorias/guardadas/", "GET", "CON-06", "Listar convocatorias guardadas",
          arreglo(referencia("ConvAfinidad")), rol="egresado")
registrar("convocatorias/historial/", "GET", "CON-07", "Listar convocatorias visitadas",
          arreglo(referencia("ConvAfinidad")), rol="egresado")
registrar("convocatorias/{id}/edicion/", "GET", "CON-08", "Leer la convocatoria propia para edición",
          "ConvGestion", rol="reclutador", errores=(404,))
registrar("convocatorias/transparencia/", "POST", "CON-09", "Evaluar transparencia sin guardar el borrador",
          "TransparenciaBorrador", rol="reclutador", entrada=convocatorias.BorradorTransparencia,
          errores=(400, 404, 409))
registrar("matching/feed/", "GET", "MAT-01", "Consultar recomendaciones de Matching",
          objeto(items=arreglo(objeto(convocatoria=referencia("ConvResumen"), match=ENTERO, chips=arreglo(TEXTO),
                                       guardada=BOOLEANO)), total=ENTERO, resumen_n=ENTERO,
                 tipos_presentes=arreglo(objeto(value=TEXTO, label=TEXTO, n=ENTERO)), n_guardadas=ENTERO),
          rol="egresado", query=matching.FiltrosFeed, errores=(400,))
registrar("notificaciones/", "GET", "NOT-01", "Consultar el buzón sin cambiar su lectura",
          objeto(items=arreglo(referencia("Aviso")), sin_leer=ENTERO), query=notificaciones.Canal, errores=(400,))
registrar("notificaciones/lectura/", "PATCH", "NOT-02", "Marcar avisos propios como leídos",
          objeto(actualizadas=ENTERO, sin_leer=ENTERO), entrada=notificaciones.EstadoLectura, errores=(400,))
registrar("taxonomia/", "GET", "TAX-01", "Consultar el catálogo académico activo", "Catalogo")
registrar("inicio/", "GET", "COR-01", "Obtener datos de portada", "Portada", rol="publica")
registrar("admin/convocatorias/", "GET", "COR-02", "Listar convocatorias en revisión",
          objeto(bandeja=arreglo(objeto(convocatoria=referencia("ConvResumen"), riesgo=TEXTO, dias=ENTERO, **DATOS_REVISION)),
                 metricas=objeto(recibidas=ENTERO, pendientes=ENTERO, validadas=ENTERO, duplicados=ENTERO,
                                indice_transparencia=ENTERO),
                 conteos=objeto(todas=ENTERO, pendiente=ENTERO, observada=ENTERO, duplicado=ENTERO, limpias=ENTERO)),
          rol="admin", query=core.FiltrosModeracion, errores=(400,))
registrar("admin/convocatorias/{id}/", "GET", "COR-03", "Abrir el detalle de moderación",
          objeto(convocatoria=referencia("ConvRevision"), faltantes=arreglo(TEXTO), alertas=DATOS_REVISION["alertas"],
                 duplicados=arreglo(objeto(convocatoria_id=ID, similitud={"type": "number"},
                                           convocatoria=referencia("ConvResumen")))),
          rol="admin", errores=(404,))
registrar("admin/convocatorias/{id}/revision/", "POST", "COR-04", "Aplicar una decisión de moderación",
          objeto(id=ID, estado=TEXTO, comentario_revision=TEXTO, fecha_publicacion=nulo(INSTANTE)),
          rol="admin", entrada=core.AccionModeracion, errores=(400, 404, 409))
registrar("admin/convocatorias/aprobacion-lote/", "POST", "COR-05", "Aprobar pendientes limpias en lote",
          objeto(aprobadas=arreglo(ID),
                 omitidas=arreglo(objeto(id=ID, motivo=opciones("con_alertas", "estado_invalido", "no_encontrada")))),
          rol="admin", entrada=core.Lote, errores=(400,))
registrar("integraciones/validar-dni/", "GET", "INT-01", "Validar un DNI contra el padrón",
          {"oneOf": [objeto(estado=opciones("no_encontrado")),
                     objeto(estado=opciones("validado"), nombres=TEXTO, carrera=TEXTO, carrera_id=ID,
                            estado_academico=TEXTO, fuente=opciones("UNSA"))]},
          rol="egresado", query=catalogos.EntradaDNI, errores=(400,))


class EsquemaV1(AutoSchema):
    def get_operation(self, path, path_regex, path_prefix, method, registry):
        self.operacion = OPERACIONES.get((path, method))
        if self.operacion is None:
            return None
        op = super().get_operation(path, path_regex, path_prefix, method, registry)
        op["summary"] = self.operacion.titulo
        op["description"] = {
            "publica": "Operación pública.",
            "autenticado": "Cuenta autenticada con access JWT.",
            "sesion": "Sesión Google Workspace verificada en Django. Requiere cookie CSRF y cabecera de la misma sesión.",
        }.get(self.operacion.rol, f"Requiere rol {self.operacion.rol} derivado en el servidor.")
        if self.operacion.ejemplo:
            contenido = op["requestBody"]["content"][APPLICATION_JSON]
            contenido["example"] = self.operacion.ejemplo
        if self.operacion.codigo == "USR-08":
            op["responses"]["200"]["headers"] = {"X-Robots-Tag": {"schema": opciones("noindex, nofollow")}}
        return op

    def get_operation_id(self):
        return self.operacion.codigo

    def get_tags(self):
        return [self.operacion.codigo.split("-")[0]]

    def get_override_parameters(self):
        return [self.operacion.query] if self.operacion.query else []

    def get_request_serializer(self):
        return self.operacion.entrada

    def get_response_serializers(self):
        respuesta = self.operacion.respuesta
        salida = {
            self.operacion.exito: OpenApiResponse(
                objeto(data=respuesta) if respuesta is not None else None,
                description="Operación completada" if respuesta is not None else "Operación completada sin cuerpo",
            ),
        }
        descripciones = {
            400: "Entrada inválida", 401: "Autenticación ausente o inválida", 403: "Permiso insuficiente o CSRF inválido",
            404: "Recurso ausente o fuera del ámbito", 409: "Estado incompatible con la operación",
        }
        salida.update({codigo: OpenApiResponse(referencia("Error"), description=descripciones[codigo])
                       for codigo in self.operacion.errores})
        return salida

    def get_auth(self):
        if self.operacion.rol == "publica":
            return []
        if self.operacion.rol == "sesion":
            return [{"sesionInstitucional": [], "cabeceraCsrf": []}]
        return [{"jwtBearer": []}]


def componentes_publicos(result, **kwargs):
    componentes = result.setdefault("components", {})
    componentes.setdefault("schemas", {}).update(COMPONENTES)
    componentes["securitySchemes"] = {
        "jwtBearer": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"},
        "sesionInstitucional": {"type": "apiKey", "in": "cookie", "name": "sessionid"},
        "cabeceraCsrf": {"type": "apiKey", "in": "header", "name": "X-CSRFToken"},
    }
    return result
