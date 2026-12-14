"""Pantalla CRUD del módulo escenas."""
from services import escenas_service
from ui.screens.recurso_screen_base import build_recurso


def build_escenas(page, on_sesion_vencida):
    return build_recurso(page, "escenas", escenas_service, on_sesion_vencida)
