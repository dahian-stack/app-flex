"""Pantalla CRUD del módulo localizaciones."""
from services import localizaciones_service
from ui.screens.recurso_screen_base import build_recurso


def build_localizaciones(page, on_sesion_vencida):
    return build_recurso(page, "localizaciones", localizaciones_service, on_sesion_vencida)
