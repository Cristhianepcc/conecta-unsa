"""Montaje del shell estático y puente de sesión para Google/allauth."""

from urllib.parse import urlsplit

from django.conf import settings
from django.contrib.auth import logout
from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import redirect
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_GET, require_http_methods


FORMATO_PNG = "image/png"

RECURSOS = {
    "original.css": "text/css",
    **{archivo + ".js": "application/javascript"
       for archivo in (
           "api", "app", "config", "ui", "paginas", "empresa", "ofertas", "gestion", "sw",
           "tailwind-3.4.17", "tailwind-config", "marcado", "componentes-vista", "layouts-vista", "publico-vista",
           "talento-vista", "empresa-vista", "gestion-vista",
           "avisos", "notificaciones-vista", "informacion",
       )},
    "manifest.webmanifest": "application/manifest+json",
    "icon-192.png": FORMATO_PNG,
    "icon-512.png": FORMATO_PNG,
    "icon-512-maskable.png": FORMATO_PNG,
    "logo-unsa.png": FORMATO_PNG,
    "landing-pabello.jpg": "image/jpeg",
    "campus.jpg": "image/jpeg",
}


def _enviar(nombre, formato):
    return FileResponse((settings.BASE_DIR / "frontend" / nombre).open("rb"), content_type=formato)


@require_GET
@never_cache
def shell(request):
    return _enviar("index.html", "text/html; charset=utf-8")


@require_GET
@never_cache
def archivo(request, archivo):
    if archivo not in RECURSOS:
        raise Http404
    return _enviar(archivo, RECURSOS[archivo])


@require_http_methods(["GET", "POST"])
@csrf_protect
@never_cache
def seguridad(request):
    if request.method == "POST":
        logout(request)
        return HttpResponse(status=204)
    return JsonResponse({"data": {"csrf": get_token(request)}})


@require_GET
@never_cache
def continuar(request):
    return redirect(destino_frontend("google"))


def destino_frontend(pantalla=""):
    destino = settings.FRONTEND_URL
    partes = urlsplit(destino)
    if partes.scheme or partes.netloc:
        origen = f"{partes.scheme}://{partes.netloc}"
        if partes.scheme not in ("http", "https") or origen not in settings.CORS_ALLOWED_ORIGINS:
            destino = "/"
    elif not destino.startswith("/") or destino.startswith("//") or "\\" in destino:
        destino = "/"
    base = destino.split("#", 1)[0]
    return f"{base}#/{pantalla}" if pantalla else base


@require_GET
@never_cache
def redireccion(request, pantalla="", identificador=None):
    credencial = pantalla == "credenciales-publicas"
    if identificador is not None:
        pantalla = f"{pantalla}/{identificador}"
    respuesta = redirect(destino_frontend(pantalla))
    if credencial:
        respuesta.headers["X-Robots-Tag"] = "noindex, nofollow"
    return respuesta
