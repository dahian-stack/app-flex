"""Descarga y gestiona reportes protegidos de MEDIAPRO API v2."""

from datetime import datetime

import httpx

from config import BASE_URL, TIMEOUT
from services.api_client import api, ApiError
from services.cache_local import CacheLocal


def _almacen():
    return CacheLocal()


def descargar(
    tipo: str,
    destino: str | None = None,
    desde: str = "",
    hasta: str = "",
    estado: str = "",
    tipo_produccion: str = "",
) -> tuple[str, bytes]:
    """Descarga el reporte y devuelve (nombre_archivo, contenido).

    No escribe archivos en el almacenamiento privado del dispositivo.
    El guardado final se realiza con FilePicker.save_file(src_bytes=...).
    El argumento destino se conserva por compatibilidad con llamadas previas.
    """
    if tipo not in {"excel", "pdf"}:
        raise ValueError("El tipo de reporte debe ser 'excel' o 'pdf'.")

    if not api.token:
        raise ApiError(401, "Debes iniciar sesión para descargar reportes.")

    params = {
        clave: valor
        for clave, valor in {
            "desde": desde,
            "hasta": hasta,
            "estado": estado,
            "tipo": tipo_produccion,
        }.items()
        if valor
    }

    url = f"{BASE_URL}/reportes/producciones/{tipo}"

    try:
        response = httpx.get(
            url,
            headers={
                "Accept": "application/octet-stream",
                "Authorization": f"Bearer {api.token}",
            },
            params=params,
            timeout=TIMEOUT * 2,
        )
    except httpx.HTTPError as exc:
        raise ApiError(
            0,
            "No se pudo conectar para descargar el reporte.",
        ) from exc

    if response.status_code >= 400:
        try:
            mensaje = response.json().get(
                "message",
                "No fue posible generar el reporte.",
            )
        except ValueError:
            mensaje = "No fue posible generar el reporte."
        raise ApiError(response.status_code, mensaje)

    extension = "xlsx" if tipo == "excel" else "pdf"
    nombre = f"mediapro-reporte-{datetime.now():%Y%m%d-%H%M%S}.{extension}"

    if not response.content:
        raise ApiError(500, "El servidor devolvió un reporte vacío.")

    return nombre, response.content


def encolar(
    tipo: str,
    desde: str = "",
    hasta: str = "",
    estado: str = "",
    tipo_produccion: str = "",
):
    """Guarda una solicitud para generarla cuando vuelva Internet."""
    if tipo not in {"excel", "pdf"}:
        raise ValueError("El tipo de reporte debe ser 'excel' o 'pdf'.")

    if not api.usuario_id:
        raise ApiError(401, "Debes iniciar sesión para solicitar un reporte.")

    filtros = {
        "desde": desde,
        "hasta": hasta,
        "estado": estado,
        "tipo_produccion": tipo_produccion,
    }

    _almacen().encolar_reporte(api.usuario_id, tipo, filtros)


def pendientes():
    """Devuelve las solicitudes pendientes de la cuenta actual."""
    if not api.usuario_id:
        return []
    return _almacen().listar_reportes_pendientes(api.usuario_id)


def eliminar_pendiente(reporte_id: int):
    """Elimina una solicitud solo después de guardar el archivo."""
    if not api.usuario_id:
        return
    _almacen().eliminar_reporte_pendiente(reporte_id, api.usuario_id)
