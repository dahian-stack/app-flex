from models import Cliente
from services import db_local
from services.api_client import api, ApiError

CLAVE_CACHE = "clientes"


def _desde_api(c: dict) -> Cliente:
    return Cliente(
        id=c["id"],
        nombre=c.get("nombre") or "",
        tipo=c.get("tipo") or "",
        contacto=c.get("contacto") or "",
        total_producciones=c.get("total_producciones") or 0,
    )


def listar(pagina: int = 1, buscar: str = ""):
    """Devuelve (lista de Cliente, meta de paginación)."""
    params = {"page": pagina}
    if buscar:
        params["buscar"] = buscar

    try:
        data = api.request("GET", "/clientes", params=params)
    except ApiError as error:
        if error.status != 0:
            raise
        guardados = db_local.leer_cache(CLAVE_CACHE)
        if guardados is None:
            raise
        if buscar:
            texto = buscar.lower()
            guardados = [
                c for c in guardados if texto in (c.get("nombre") or "").lower()
            ]
        return [_desde_api(c) for c in guardados], {
            "current_page": 1,
            "last_page": 1,
            "per_page": len(guardados) or 1,
            "total": len(guardados),
        }

    return [_desde_api(c) for c in data["data"]], data["meta"]


def todos():
    """Trae todos los clientes, recorriendo las páginas de la API."""
    clientes, pagina = [], 1
    while True:
        lote, meta = listar(pagina)
        clientes += lote
        if pagina >= meta["last_page"]:
            break
        pagina += 1
    return clientes


def crear(datos: dict):
    return api.request("POST", "/clientes", json=datos)


def actualizar(id_cliente: int, datos: dict):
    return api.request("PUT", f"/clientes/{id_cliente}", json=datos)


def eliminar(id_cliente: int):
    return api.request("DELETE", f"/clientes/{id_cliente}")


def sincronizar_cache() -> int:
    """Descarga todos los clientes y los guarda en la base local."""
    items, pagina = [], 1
    while True:
        data = api.request("GET", "/clientes", params={"page": pagina})
        items += data["data"]
        if pagina >= data["meta"]["last_page"]:
            break
        pagina += 1
    db_local.guardar_cache(CLAVE_CACHE, items)
    return len(items)
