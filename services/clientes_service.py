from models import Cliente
from services.api_client import api


def _desde_api(c: dict) -> Cliente:
    return Cliente(
        id=c["id"],
        nombre=c.get("nombre") or "",
        tipo=c.get("tipo") or "",
        contacto=c.get("contacto") or "",
        total_producciones=c.get("total_producciones") or 0,
    )


def listar(pagina: int = 1, buscar: str = ""):
    """Devuelve (lista de Cliente, información de paginación)."""
    params = {"page": pagina}

    if buscar:
        params["buscar"] = buscar

    respuesta = api.request("GET", "/clientes", params=params)

    return (
        [_desde_api(c) for c in respuesta["data"]],
        respuesta.get("pagination", {})
    )


def todos():
    """Trae todos los clientes, recorriendo las páginas de la API."""
    clientes = []
    pagina = 1

    while True:
        lote, paginacion = listar(pagina)
        clientes += lote

        total_paginas = paginacion.get("pages", pagina)

        if pagina >= total_paginas:
            break

        pagina += 1

    return clientes


def crear(datos: dict):
    return api.request("POST", "/clientes", json=datos)


def actualizar(id_cliente: int, datos: dict):
    return api.request("PUT", f"/clientes/{id_cliente}", json=datos)


def eliminar(id_cliente: int):
    return api.request("DELETE", f"/clientes/{id_cliente}")
