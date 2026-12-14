from models import PlanRodaje
from services.api_client import api


def listar(pagina: int = 1, filtros: dict | None = None):
    """Devuelve (lista de PlanRodaje, información de paginación)."""
    params = {"page": pagina}

    for clave, valor in (filtros or {}).items():
        if valor not in (None, ""):
            params[clave] = valor

    respuesta = api.request("GET", "/planes-rodaje", params=params)

    return (
        [PlanRodaje.desde_api(d) for d in respuesta["data"]],
        respuesta.get("pagination", {})
    )


def todos(filtros: dict | None = None):
    """Trae todos los planes de rodaje recorriendo las páginas."""
    planes = []
    pagina = 1

    while True:
        lote, paginacion = listar(pagina, filtros)
        planes += lote

        total_paginas = paginacion.get("pages", pagina)

        if pagina >= total_paginas:
            break

        pagina += 1

    return planes


def crear(datos: dict):
    return api.request("POST", "/planes-rodaje", json=_limpiar(datos))


def actualizar(id_plan: int, datos: dict):
    return api.request(
        "PUT",
        f"/planes-rodaje/{id_plan}",
        json=_limpiar(datos)
    )


def eliminar(id_plan: int):
    return api.request("DELETE", f"/planes-rodaje/{id_plan}")


def _limpiar(datos: dict) -> dict:
    return {
        clave: valor
        for clave, valor in datos.items()
        if valor is not None and valor != ""
    }
