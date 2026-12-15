"""Descarga y gestión de reportes protegidos de MEDIAPRO API v2."""

from datetime import datetime
from pathlib import Path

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
) -> str:
    """Solicita y guarda un reporte Excel o PDF desde la API."""

    if tipo not in {"excel", "pdf"}:
        raise ValueError("El tipo de reporte debe ser 'excel' o 'pdf'.")

    if not api.token:
        raise ApiError(401, "Debes iniciar sesión para descargar reportes.")

    params = {
        k: v
        for k, v in {
            "desde": desde,
            "hasta": hasta,
            "estado": estado,
            "tipo": tipo_produccion,
        }.items()
        if v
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

    # En Android se intenta usar el almacenamiento de la aplicación.
    carpeta_descargas = Path.home() / "Downloads"

    try:
        carpeta_descargas.mkdir(parents=True, exist_ok=True)
    except OSError:
        carpeta_descargas = Path.home()

    nombre = (
        f"mediapro-reporte-{datetime.now():%Y%m%d-%H%M%S}.{extension}"
    )

    ruta = Path(destino) if destino else carpeta_descargas / nombre
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_bytes(response.content)

    return str(ruta)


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

    _almacen().encolar_reporte(
        api.usuario_id,
        tipo,
        filtros,
    )


def pendientes():
    """Devuelve las solicitudes pendientes de la cuenta actual."""

    if not api.usuario_id:
        return []

    return _almacen().listar_reportes_pendientes(api.usuario_id)


def procesar_pendientes():
    """
    Genera los reportes pendientes de la cuenta actual.
    Devuelve una lista con los archivos generados.
    """

    if not api.token or not api.usuario_id:
        return []

    almacen = _almacen()
    usuario_id = api.usuario_id
    solicitudes = almacen.listar_reportes_pendientes(usuario_id)

    generados = []

    for solicitud in solicitudes:
        filtros = solicitud["filtros"]

        try:
            ruta = descargar(
                tipo=solicitud["tipo"],
                desde=filtros.get("desde", ""),
                hasta=filtros.get("hasta", ""),
                estado=filtros.get("estado", ""),
                tipo_produccion=filtros.get("tipo_produccion", ""),
            )

            almacen.eliminar_reporte_pendiente(
                solicitud["id"],
                usuario_id,
            )

            generados.append({
                "tipo": solicitud["tipo"],
                "ruta": ruta,
            })

        except ApiError as exc:
            if exc.status == 0:
                # No hay conexión: se conserva esta solicitud y las demás.
                break

            if exc.status == 401:
                # La sesión venció: no se elimina la solicitud.
                break

            # Otros errores se conservan para no perder la solicitud.
            continue

    return generados
