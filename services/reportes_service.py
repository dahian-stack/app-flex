"""Descarga de los reportes que genera Laravel (Excel y PDF)."""

import os
import re

import httpx

from config import BASE_URL
from services import db_local
from services.api_client import api, ApiError

EXTENSIONES = {"excel": "xlsx", "pdf": "pdf"}


def descargar(formato: str, filtros: dict | None = None):
    """Descarga el reporte y devuelve (nombre, ruta local del archivo)."""
    if formato not in EXTENSIONES:
        raise ValueError("Formato no soportado: " + formato)

    params = {clave: valor for clave, valor in (filtros or {}).items() if valor}
    url = BASE_URL + "/reportes/producciones/" + formato

    try:
        with httpx.stream(
            "GET",
            url,
            headers={"Authorization": "Bearer " + (api.token or "")},
            params=params,
            timeout=90,
        ) as respuesta:
            if respuesta.status_code == 401:
                raise ApiError(401, "Tu sesion vencio. Vuelve a iniciar sesion.")
            if respuesta.status_code >= 400:
                raise ApiError(
                    respuesta.status_code,
                    "No se pudo generar el reporte (error "
                    + str(respuesta.status_code)
                    + ").",
                )
            contenido = b"".join(respuesta.iter_bytes())
            nombre = _nombre_archivo(respuesta.headers.get("content-disposition"))
    except httpx.HTTPError as error:
        raise ApiError(
            0, "No hay conexion con el servidor. Intenta de nuevo."
        ) from error

    if not nombre:
        nombre = "reporte." + EXTENSIONES[formato]

    carpeta = os.path.join(db_local.directorio(), "reportes")
    os.makedirs(carpeta, exist_ok=True)
    destino = os.path.join(carpeta, nombre)

    with open(destino, "wb") as archivo:
        archivo.write(contenido)

    return nombre, destino


def _nombre_archivo(cabecera: str | None):
    if not cabecera:
        return None
    encontrado = re.search(r'filename="?([^";]+)"?', cabecera)
    return encontrado.group(1) if encontrado else None
