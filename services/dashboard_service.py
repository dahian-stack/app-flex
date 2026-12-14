from services import producciones_service, _recursos_base
from services.api_client import api


RECURSOS_DASHBOARD = (
    ("total_localizaciones", "localizaciones"),
    ("total_personal", "personal"),
    ("total_escenas", "escenas"),
    ("total_equipos_tecnicos", "equipos-tecnicos"),
)


def cargar():
    """Devuelve el resumen y producciones, incluyendo los totales de recursos V2."""
    resumen = api.request("GET", "/dashboard/resumen").get("data") or {}
    # El total_items de la paginación representa el total real, no solo la página visible.
    for clave, recurso in RECURSOS_DASHBOARD:
        _, meta = _recursos_base.listar(recurso, pagina=1)
        resumen[clave] = meta.get("total_items", 0)
    producciones = producciones_service.todas()
    return resumen, producciones
