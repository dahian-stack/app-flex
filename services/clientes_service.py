from models import Cliente
from services.api_client import api


def todos():
    """Trae todos los clientes, recorriendo las páginas de la API."""
    clientes, pagina = [], 1
    while True:
        data = api.request("GET", "/clientes", params={"page": pagina})
        clientes += [Cliente(id=c["id"], nombre=c["nombre"], tipo=c.get("tipo") or "")
                     for c in data["data"]]
        if pagina >= data["meta"]["last_page"]:
            break
        pagina += 1
    return clientes