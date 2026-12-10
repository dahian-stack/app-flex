"""Sincronizacion de la copia local con la API."""

from services import clientes_service, db_local, producciones_service


def sincronizar() -> dict:
    """Descarga producciones y clientes y actualiza la copia local."""
    total_producciones = producciones_service.sincronizar_cache()
    total_clientes = clientes_service.sincronizar_cache()
    db_local.marcar_sincronizacion()
    return {"producciones": total_producciones, "clientes": total_clientes}
