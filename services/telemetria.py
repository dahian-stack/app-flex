"""Registro de errores en Sentry y en Better Stack.

Ambos son opcionales: si no hay DSN o token configurado, no hace nada y la app
sigue funcionando igual.
"""

import json

import httpx

from config import APP_VERSION, BETTERSTACK_SOURCE_TOKEN, SENTRY_DSN

try:
    import sentry_sdk
except ImportError:  # la app funciona aunque el paquete no este instalado
    sentry_sdk = None


def iniciar_sentry():
    if sentry_sdk is None or not SENTRY_DSN:
        return
    sentry_sdk.init(
        dsn=SENTRY_DSN,
        environment="production",
        release=APP_VERSION,
        traces_sample_rate=0.2,
    )


def capturar(error, contexto: dict | None = None):
    """Manda la excepcion a Sentry."""
    if sentry_sdk is None or not SENTRY_DSN:
        return
    with sentry_sdk.push_scope() as scope:
        for clave, valor in (contexto or {}).items():
            scope.set_extra(clave, valor)
        sentry_sdk.capture_exception(error)


def registrar(mensaje: str, nivel: str = "error", contexto: dict | None = None):
    """Manda una linea de log a Better Stack."""
    if not BETTERSTACK_SOURCE_TOKEN:
        return
    cuerpo = {
        "message": mensaje,
        "level": nivel,
        "app": "mediapro-movil",
        "release": APP_VERSION,
    }
    cuerpo.update(contexto or {})
    try:
        httpx.post(
            "https://in.logs.betterstack.com",
            headers={
                "Authorization": "Bearer " + BETTERSTACK_SOURCE_TOKEN,
                "Content-Type": "application/json",
            },
            content=json.dumps(cuerpo, ensure_ascii=False),
            timeout=5,
        )
    except httpx.HTTPError:
        pass
