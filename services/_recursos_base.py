"""Operaciones CRUD para catálogos de la API MEDIAPRO V2."""
from services.api_client import api


ENDPOINTS = {
    "localizaciones": "/localizaciones",
    "personal": "/personal",
    "escenas": "/escenas",
    "equipos-tecnicos": "/equipos-tecnicos",
}


def _normalizar_paginacion(respuesta: dict, cantidad: int) -> dict:
    """La API V2 devuelve pagination en escenas y meta en catálogos compartidos."""
    origen = respuesta.get("pagination") or respuesta.get("meta") or {}
    return {
        "page": origen.get("page", origen.get("current_page", 1)),
        "pages": origen.get("pages", origen.get("last_page", 1)),
        "total_items": origen.get("total_items", origen.get("total", cantidad)),
        "per_page": origen.get("per_page", 10),
    }


def listar(recurso: str, pagina: int = 1, buscar: str = ""):
    if recurso not in ENDPOINTS:
        raise ValueError(f"Recurso no admitido: {recurso}")
    params = {"page": pagina, "per_page": 10}
    if buscar:
        params["buscar"] = buscar
    respuesta = api.request("GET", ENDPOINTS[recurso], params=params)
    items = respuesta.get("data") or []
    return items, _normalizar_paginacion(respuesta, len(items))


def crear(recurso: str, datos: dict):
    return api.request("POST", ENDPOINTS[recurso], json=datos)


def actualizar(recurso: str, identificador: int, datos: dict):
    return api.request("PUT", f"{ENDPOINTS[recurso]}/{identificador}", json=datos)


def eliminar(recurso: str, identificador: int):
    return api.request("DELETE", f"{ENDPOINTS[recurso]}/{identificador}")
