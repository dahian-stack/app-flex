from models import PlanRodaje
from services.api_client import api


def listar(pagina: int = 1, filtros: dict | None = None):
    """Devuelve (lista de PlanRodaje, meta de paginación)."""
    params = {"page": pagina}
    for clave, valor in (filtros or {}).items():
        if valor:
            params[clave] = valor
    data = api.request("GET", "/planes-rodaje", params=params)
    return [PlanRodaje.desde_api(d) for d in data["data"]], data["meta"]


def todos():
    """Trae todos los planes, recorriendo las páginas de la API."""
    items, pagina = [], 1
    while True:
        lote, meta = listar(pagina)
        items += lote
        if pagina >= meta["last_page"]:
            break
        pagina += 1
    return items


def crear(datos: dict):
    return api.request("POST", "/planes-rodaje", json=datos)


def actualizar(id_plan: int, datos: dict):
    return api.request("PUT", f"/planes-rodaje/{id_plan}", json=datos)


def eliminar(id_plan: int):
    return api.request("DELETE", f"/planes-rodaje/{id_plan}")