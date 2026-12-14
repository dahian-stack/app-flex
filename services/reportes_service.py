"""Descarga reportes protegidos de MEDIAPRO API v2."""
from datetime import datetime
from pathlib import Path
import httpx
from config import BASE_URL, TIMEOUT
from services.api_client import api, ApiError


def descargar(tipo: str, destino: str | None = None, desde: str = "", hasta: str = "", estado: str = "", tipo_produccion: str = "") -> str:
    if tipo not in {"excel", "pdf"}:
        raise ValueError("El tipo de reporte debe ser 'excel' o 'pdf'.")
    if not api.token:
        raise ApiError(401, "Debes iniciar sesión para descargar reportes.")

    params = {k: v for k, v in {"desde": desde, "hasta": hasta, "estado": estado, "tipo": tipo_produccion}.items() if v}
    url = f"{BASE_URL}/reportes/producciones/{tipo}"
    try:
        response = httpx.get(
            url,
            headers={"Accept": "application/octet-stream", "Authorization": f"Bearer {api.token}"},
            params=params,
            timeout=TIMEOUT * 2,
        )
    except httpx.HTTPError as exc:
        raise ApiError(0, "No se pudo conectar para descargar el reporte.") from exc

    if response.status_code >= 400:
        try:
            mensaje = response.json().get("message", "No fue posible generar el reporte.")
        except ValueError:
            mensaje = "No fue posible generar el reporte."
        raise ApiError(response.status_code, mensaje)

    extension = "xlsx" if tipo == "excel" else "pdf"
    carpeta_descargas = Path.home() / "Downloads"
    carpeta_descargas.mkdir(parents=True, exist_ok=True)

    ruta = Path(destino) if destino else carpeta_descargas / f"mediapro-reporte-{datetime.now():%Y%m%d-%H%M%S}.{extension}"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_bytes(response.content)
    return str(ruta)
