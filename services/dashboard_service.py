from services import producciones_service
from services.api_client import api


def cargar():
    """Devuelve (resumen de la API, lista de todas las producciones)."""
    resumen = api.request("GET", "/dashboard/resumen")["data"]
    producciones = producciones_service.todas()
    return resumen, producciones