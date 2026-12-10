from models import Produccion
from services import db_local
from services.api_client import api, ApiError

CLAVE_CACHE = "producciones"

_CAMPOS_FILTRO = {"Estado": "estado", "Etapa": "etapa", "Tipo": "tipo"}


def listar(pagina: int = 1, buscar: str = "", es_admin: bool = True, filtros: dict | None = None):
    """Devuelve (lista de Produccion, meta de paginación).

    Si no hay conexión y existen datos guardados, devuelve la copia local.
    """
    ruta = "/producciones" if es_admin else "/mis-producciones"
    params = {"page": pagina}
    if es_admin:
        if buscar:
            params["buscar"] = buscar
        for clave, valor in (filtros or {}).items():
            if valor:
                params[clave] = valor

    try:
        data = api.request("GET", ruta, params=params)
    except ApiError as error:
        if error.status != 0 or not es_admin:
            raise
        guardadas = _filtrar_cache(buscar, filtros)
        if guardadas is None:
            raise
        return [Produccion.desde_api(d) for d in guardadas], _meta_local(guardadas)

    return [Produccion.desde_api(d) for d in data["data"]], data["meta"]


def _limpiar(datos: dict) -> dict:
    return {k: v for k, v in datos.items() if v not in (None, "")}


def crear(datos: dict):
    return api.request("POST", "/producciones", json=_limpiar(datos))


def actualizar(id_produccion: int, datos: dict):
    return api.request("PUT", f"/producciones/{id_produccion}", json=_limpiar(datos))


def eliminar(id_produccion: int):
    return api.request("DELETE", f"/producciones/{id_produccion}")


def todas():
    """Trae todas las producciones, recorriendo las páginas de la API."""
    items, pagina = [], 1
    while True:
        lote, meta = listar(pagina, "", True)
        items += lote
        if pagina >= meta["last_page"]:
            break
        pagina += 1
    return items


def sincronizar_cache() -> int:
    """Descarga todas las producciones y las guarda en la base local."""
    items, pagina = [], 1
    while True:
        data = api.request("GET", "/producciones", params={"page": pagina})
        items += data["data"]
        if pagina >= data["meta"]["last_page"]:
            break
        pagina += 1
    db_local.guardar_cache(CLAVE_CACHE, items)
    return len(items)


def _filtrar_cache(buscar: str, filtros: dict | None):
    guardadas = db_local.leer_cache(CLAVE_CACHE)
    if guardadas is None:
        return None

    if buscar:
        texto = buscar.lower()
        guardadas = [
            d for d in guardadas
            if texto in (d.get("titulo") or "").lower()
        ]

    for clave, valor in (filtros or {}).items():
        if not valor:
            continue
        if clave in ("ID_cliente", "id_cliente", "cliente_id"):
            guardadas = [
                d for d in guardadas
                if str((d.get("cliente") or {}).get("id")) == str(valor)
            ]
            continue
        campo = _CAMPOS_FILTRO.get(clave, clave.lower())
        guardadas = [
            d for d in guardadas if str(d.get(campo)) == str(valor)
        ]

    return guardadas


def _meta_local(items) -> dict:
    total = len(items)
    return {
        "current_page": 1,
        "last_page": 1,
        "per_page": total or 1,
        "total": total,
    }
