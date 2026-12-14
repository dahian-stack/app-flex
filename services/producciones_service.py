from models import Produccion
from services.api_client import api


def listar(pagina: int = 1, buscar: str = "", es_admin: bool = True, filtros: dict | None = None):
    """Devuelve (lista de Produccion, información de paginación)."""
    ruta = "/producciones" if es_admin else "/mis-producciones"

    params = {"page": pagina}

    if es_admin:
        if buscar:
            params["buscar"] = buscar

        for clave, valor in (filtros or {}).items():
            if valor:
                params[clave] = valor

    respuesta = api.request("GET", ruta, params=params)

    return (
        [Produccion.desde_api(d) for d in respuesta["data"]],
        respuesta.get("pagination", {})
    )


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
    items = []
    pagina = 1

    while True:
        lote, paginacion = listar(pagina, "", True)
        items += lote

        total_paginas = paginacion.get("pages", pagina)

        if pagina >= total_paginas:
            break

        pagina += 1

    return items
